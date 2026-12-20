import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from services.telegram_bridge import TelegramBridge, TelegramStore


class TelegramTest(unittest.IsolatedAsyncioTestCase):
    async def test_authorized_updates_are_deduplicated_and_reach_agent(self):
        with tempfile.TemporaryDirectory() as directory:
            agent = type("Agent", (), {"ask": AsyncMock(return_value="Respuesta")})()
            bridge = TelegramBridge(agent, Path(directory))
            bridge.store.save_config({"enabled": True, "token": "test", "chat_ids": ["12"], "user_ids": ["34"]})
            stop = asyncio.Event()
            updates = [
                {"update_id": 1, "message": {"chat": {"id": 12}, "from": {"id": 34}, "text": "enciende la luz"}},
                {"update_id": 2, "message": {"chat": {"id": 12}, "from": {"id": 99}, "text": "no autorizado"}},
                {"update_id": 3, "message": {"chat": {"id": 99}, "from": {"id": 34}, "text": "otro chat"}},
            ]
            def api(*args):
                stop.set()
                return updates + updates
            with patch("services.telegram_bridge.telegram_api", api):
                await bridge.poll(stop)
            with bridge.store.connect() as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM updates").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT value FROM state WHERE key='offset'").fetchone()[0], "4")
            stop.clear()
            async def answer(*args, **kwargs):
                stop.set()
                return "Respuesta"
            agent.ask.side_effect = answer
            await bridge.process(stop)
            agent.ask.assert_awaited_once()
            self.assertIn("enciende la luz", agent.ask.call_args.args[0])
            self.assertEqual(agent.ask.call_args.kwargs["task"], "homeassistant")
            with bridge.store.connect() as db:
                self.assertEqual(db.execute("SELECT status FROM updates").fetchone()[0], "completed")
                self.assertEqual(db.execute("SELECT body FROM messages WHERE status='queued'").fetchone()[0], "Respuesta")

    async def test_restart_does_not_repeat_uncertain_actions(self):
        with tempfile.TemporaryDirectory() as directory:
            bridge = TelegramBridge(object(), Path(directory))
            with bridge.store.connect() as db:
                db.execute("INSERT INTO updates(id,chat,sender,body,status) VALUES (1,'12','34','accion','running')")
            stop = asyncio.Event()
            stop.set()
            await bridge.run(stop)
            with bridge.store.connect() as db:
                self.assertEqual(db.execute("SELECT status FROM updates").fetchone()[0], "interrupted")

    async def test_public_snapshot_hides_token(self):
        with tempfile.TemporaryDirectory() as directory:
            store = TelegramStore(Path(directory))
            store.save_config({"enabled": False, "token": "secret", "chat_ids": [], "user_ids": []})
            self.assertNotIn("token", store.snapshot()["config"])


class HomeAssistantTelegramTest(unittest.TestCase):
    def test_homeassistant_events_are_authorized_and_deduplicated(self):
        with tempfile.TemporaryDirectory() as directory:
            bridge = TelegramBridge(object(), Path(directory))
            cfg = {"ha_entry_id": "casa", "chat_ids": ["12"], "user_ids": ["34"]}
            event = {"bot": {"config_entry_id": "casa"}, "chat_id": 12,
                     "user_id": 34, "id": 8, "text": "consulta"}
            bridge.receive_homeassistant("telegram_text", event, cfg)
            bridge.receive_homeassistant("telegram_text", event, cfg)
            bridge.receive_homeassistant("telegram_text", {**event, "user_id": 99}, cfg)
            bridge.receive_homeassistant("telegram_text", {**event, "bot": {"config_entry_id": "other"}}, cfg)
            with bridge.store.connect() as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM updates").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT body FROM updates").fetchone()[0], "consulta")
