"""Telegram text channel using the official Bot API and durable local queues."""
from __future__ import annotations

import asyncio
from contextlib import contextmanager
import json
import os
import hashlib
import sqlite3
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from websockets.asyncio.client import connect


class TelegramStore:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)
        root.chmod(0o700)
        self.config_path = root / "config.json"
        self.path = root / "telegram.sqlite3"
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS updates (
                    id INTEGER PRIMARY KEY, chat TEXT NOT NULL, sender TEXT NOT NULL,
                    body TEXT NOT NULL, status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY, chat TEXT NOT NULL, name TEXT NOT NULL,
                    body TEXT NOT NULL, mine INTEGER NOT NULL, time REAL NOT NULL,
                    status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            """)
            columns = {row[1] for row in db.execute("PRAGMA table_info(updates)")}
            if "received_at" not in columns:
                db.execute("ALTER TABLE updates ADD COLUMN received_at REAL NOT NULL DEFAULT 0")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def config(self):
        try:
            return json.loads(self.config_path.read_text())
        except FileNotFoundError:
            return {"enabled": False, "token": "", "chat_ids": [], "user_ids": []}

    def save_config(self, value):
        staging = self.config_path.with_suffix(".tmp")
        staging.write_text(json.dumps(value))
        staging.chmod(0o600)
        staging.replace(self.config_path)

    def state(self, key, value):
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO state VALUES (?,?)", (key, str(value)))

    def snapshot(self):
        with self.connect() as db:
            rows = db.execute("SELECT * FROM messages ORDER BY id DESC LIMIT 1000").fetchall()
            state = dict(db.execute("SELECT key,value FROM state"))
        chats = {}
        for row in reversed(rows):
            chat = chats.setdefault(row["chat"], {"name": row["name"], "messages": []})
            chat["messages"].append({
                "body": row["body"], "mine": bool(row["mine"]), "time": row["time"],
                "status": row["status"], "author": row["name"],
            })
        cfg = self.config()
        return {"chats": chats, "state": state, "config": {
            "enabled": cfg["enabled"], "configured": bool(cfg.get("token")) or cfg.get("transport") == "homeassistant",
            "transport": cfg.get("transport", "direct"),
            "chat_ids": cfg["chat_ids"], "user_ids": cfg["user_ids"],
            "bot_name": cfg.get("bot_name", ""),
        }}

    def queue(self, chat, body):
        with self.connect() as db:
            db.execute("INSERT INTO messages(chat,name,body,mine,time,status) VALUES (?,?,?,?,?,?)",
                       (chat, chat, body, 1, time.time(), "queued"))


def telegram_api(token, method, data=None):
    request = urllib.request.Request(
        "https://api.telegram.org/bot" + token + "/" + method,
        data=json.dumps(data or {}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            result = json.load(response)
    except Exception:
        raise RuntimeError("No se pudo completar la petición a Telegram") from None
    if not result.get("ok"):
        raise RuntimeError("Telegram rechazó la petición")
    return result["result"]


def ha_connection():
    options = json.loads(Path("/data/options.json").read_text())
    token = options.get("home_assistant_token") or options.get("ha_long_lived_token")
    if not token:
        token = os.environ.get("HOME_ASSISTANT_TOKEN") or os.environ.get("HA_LONG_LIVED_TOKEN")
    if not token:
        raise RuntimeError("Falta el acceso a Home Assistant")
    return "http://homeassistant:8123", token


def ha_send(cfg, chat, text):
    base, token = ha_connection()
    data = {"config_entry_id": cfg["ha_entry_id"], "chat_id": int(chat),
            "message": text, "parse_mode": "plain_text"}
    request = urllib.request.Request(base + "/api/services/telegram_bot/send_message",
        data=json.dumps(data).encode(), headers={"Authorization": "Bearer " + token,
                                                "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            response.read()
    except Exception:
        raise RuntimeError("Home Assistant no pudo enviar el mensaje de Telegram") from None


class TelegramBridge:
    def __init__(self, agent, root: Path):
        self.agent = agent
        self.store = TelegramStore(root)

    async def run(self, stop):
        # Never replay an action whose result became uncertain during a restart.
        with self.store.connect() as db:
            db.execute("UPDATE updates SET status='interrupted' WHERE status='running'")
            db.execute("UPDATE messages SET status='uncertain' WHERE status='sending'")
        tasks = [asyncio.create_task(self.poll(stop)),
                 asyncio.create_task(self.process(stop)),
                 asyncio.create_task(self.send(stop))]
        try:
            await stop.wait()
        finally:
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)

    async def poll(self, stop):
        while not stop.is_set():
            cfg = self.store.config()
            if cfg["enabled"] and cfg.get("transport") == "homeassistant":
                try:
                    await self.listen_homeassistant(stop, cfg)
                except Exception:
                    self.store.state("connection", "error")
                    await asyncio.sleep(5)
                continue
            if not cfg["enabled"] or not cfg.get("token") or not cfg["chat_ids"] or not cfg["user_ids"]:
                self.store.state("connection", "disabled")
                await asyncio.sleep(2)
                continue
            try:
                with self.store.connect() as db:
                    row = db.execute("SELECT value FROM state WHERE key='offset'").fetchone()
                updates = await asyncio.to_thread(
                    telegram_api, cfg["token"], "getUpdates",
                    {"offset": int(row[0]) if row else 0, "timeout": 25, "allowed_updates": ["message"]},
                )
                if self.store.config() != cfg:
                    continue
                for update in updates:
                    message = update.get("message", {})
                    chat = str(message.get("chat", {}).get("id", ""))
                    sender = str(message.get("from", {}).get("id", ""))
                    body = message.get("text", "").strip()
                    name = message.get("chat", {}).get("title") or message.get("from", {}).get("first_name") or chat
                    with self.store.connect() as db:
                        if (chat in cfg["chat_ids"] and sender in cfg["user_ids"] and body
                                and message.get("date", 0) >= cfg.get("enabled_since", 0)):
                            inserted = db.execute(
                                "INSERT OR IGNORE INTO updates(id,chat,sender,body,status,received_at) VALUES (?,?,?,?,?,?)",
                                (update["update_id"], chat, sender, body, "pending", time.time()),
                            ).rowcount
                            if inserted:
                                db.execute("INSERT INTO messages(chat,name,body,mine,time,status) VALUES (?,?,?,?,?,?)",
                                           (chat, name, body, 0, time.time(), "received"))
                        db.execute("INSERT OR REPLACE INTO state VALUES ('offset',?)",
                                   (str(update["update_id"] + 1),))
                self.store.state("connection", "connected")
            except Exception:
                self.store.state("connection", "error")
                await asyncio.sleep(5)

    def receive_homeassistant(self, event_type, data, cfg):
        if data.get("bot", {}).get("config_entry_id") != cfg["ha_entry_id"]:
            return
        chat, sender = str(data.get("chat_id", "")), str(data.get("user_id", ""))
        if chat not in cfg["chat_ids"] or sender not in cfg["user_ids"]:
            return
        if event_type == "telegram_command":
            body = " ".join([data.get("command", ""), *data.get("args", [])]).strip()
        else:
            body = str(data.get("text", "")).strip()
        if not body:
            return
        ident = int.from_bytes(hashlib.sha256(
            (chat + ":" + str(data.get("id"))).encode()).digest()[:8], "big") & ((1 << 63) - 1)
        with self.store.connect() as db:
            inserted = db.execute("INSERT OR IGNORE INTO updates(id,chat,sender,body,status,received_at) VALUES (?,?,?,?,?,?)",
                                  (ident, chat, sender, body, "pending", time.time())).rowcount
            if inserted:
                db.execute("INSERT INTO messages(chat,name,body,mine,time,status) VALUES (?,?,?,?,?,?)",
                    (chat, data.get("from_first") or chat, body, 0, time.time(), "received"))

    async def listen_homeassistant(self, stop, cfg):
        base, token = ha_connection()
        parts = urlsplit(base)
        uri = urlunsplit(("wss" if parts.scheme == "https" else "ws", parts.netloc, "/api/websocket", "", ""))
        async with connect(uri, max_size=8 * 1024 * 1024) as ws:
            await ws.recv()
            await ws.send(json.dumps({"type": "auth", "access_token": token}))
            if json.loads(await ws.recv()).get("type") != "auth_ok":
                raise RuntimeError("Home Assistant rechazó la autenticación")
            for ident, event in enumerate(("telegram_text", "telegram_command"), 1):
                await ws.send(json.dumps({"id": ident, "type": "subscribe_events", "event_type": event}))
                result = json.loads(await ws.recv())
                if not result.get("success"):
                    raise RuntimeError("No se pudo suscribir a Telegram")
            self.store.state("connection", "connected")
            while not stop.is_set() and self.store.config() == cfg:
                try:
                    result = json.loads(await asyncio.wait_for(ws.recv(), timeout=3))
                except asyncio.TimeoutError:
                    continue
                event = result.get("event", {})
                self.receive_homeassistant(event.get("event_type"), event.get("data", {}), cfg)

    async def process(self, stop):
        while not stop.is_set():
            cfg = self.store.config()
            with self.store.connect() as db:
                row = db.execute("SELECT * FROM updates WHERE status='pending' ORDER BY received_at,id LIMIT 1").fetchone()
                if row and cfg["enabled"]:
                    db.execute("UPDATE updates SET status='running' WHERE id=?", (row["id"],))
            if not row or not cfg["enabled"]:
                await asyncio.sleep(1)
                continue
            if row["chat"] not in cfg["chat_ids"] or row["sender"] not in cfg["user_ids"]:
                self.store.state("last_result", "Mensaje pendiente rechazado por autorización")
                with self.store.connect() as db:
                    db.execute("UPDATE updates SET status='rejected' WHERE id=?", (row["id"],))
                continue
            try:
                request = (
                    f"[Canal Telegram. Usuario autorizado {row['sender']}, chat {row['chat']}. "
                    "La respuesta final se enviará automáticamente a este chat. "
                    "Aplica las mismas confirmaciones y permisos de las conversaciones de Codexon.]\n\n"
                    + row["body"]
                )
                answer = await self.agent.ask(request, task="homeassistant")
                self.store.queue(row["chat"], str(answer))
                status = "completed"
            except Exception:
                self.store.queue(row["chat"], "La petición se interrumpió. Revisa el resultado antes de repetir una acción.")
                status = "failed"
            with self.store.connect() as db:
                db.execute("UPDATE updates SET status=? WHERE id=?", (status, row["id"]))

    async def send(self, stop):
        while not stop.is_set():
            cfg = self.store.config()
            with self.store.connect() as db:
                row = db.execute("SELECT * FROM messages WHERE status='queued' ORDER BY id LIMIT 1").fetchone()
                if row and cfg["enabled"]:
                    db.execute("UPDATE messages SET status='sending' WHERE id=?", (row["id"],))
            if not row or not cfg["enabled"]:
                await asyncio.sleep(1)
                continue
            status = "rejected"
            if row["chat"] in cfg["chat_ids"]:
                try:
                    for offset in range(0, len(row["body"]), 3500):
                        text = row["body"][offset:offset + 3500]
                        if cfg.get("transport") == "homeassistant":
                            await asyncio.to_thread(ha_send, cfg, row["chat"], text)
                        else:
                            await asyncio.to_thread(telegram_api, cfg["token"], "sendMessage",
                                                    {"chat_id": row["chat"], "text": text})
                    status = "sent"
                except Exception:
                    status = "uncertain"
            with self.store.connect() as db:
                db.execute("UPDATE messages SET status=? WHERE id=?", (status, row["id"]))
