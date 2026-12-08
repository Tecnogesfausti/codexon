"""Independent, persistent checks and evidence-based surveillance reports."""
import asyncio
import contextlib
import datetime as dt
import json
import sqlite3
import time
from zoneinfo import ZoneInfo

from services.security_visual import camera_configs, model_setting, timestamp, utc_now
from services.security_image_storage import put_setting


def schema(conn):
    conn.execute('CREATE TABLE IF NOT EXISTS security_health_samples (at REAL NOT NULL, camera TEXT NOT NULL, result_json TEXT NOT NULL, PRIMARY KEY(at,camera))')
    conn.commit()


def report(conn, profile, *, start=None, end=None, case_id=None):
    schema(conn)
    now = time.time()
    health = model_setting(conn, 'security_visual.health')
    sampled = timestamp(health.get('at'))
    health['stale'] = sampled is None or now - sampled > 180
    zone = ZoneInfo(profile.timezone)
    today = dt.datetime.now(zone).replace(hour=8, minute=0, second=0, microsecond=0)
    end = min(now, today.timestamp()) if end is None else end
    start = (today - dt.timedelta(hours=12)).timestamp() if start is None else start
    if not start < end or end - start > 31 * 86400:
        raise ValueError('El intervalo debe estar ordenado y ser inferior a 31 días.')
    rows = conn.execute('SELECT camera,result_json FROM security_health_samples WHERE at>=? AND at<? ORDER BY at', (start,end)).fetchall()
    coverage = {config.name: {'samples':0, 'healthy_samples':0, 'armed_samples':0} for config in camera_configs(profile)}
    for camera, raw in rows:
        item = json.loads(raw)
        stats = coverage.setdefault(camera, {'samples':0, 'healthy_samples':0, 'armed_samples':0})
        stats['samples'] += 1
        stats['healthy_samples'] += bool(item['healthy'])
        stats['armed_samples'] += item.get('arming') in ('total','night')
    for stats in coverage.values():
        stats['checked_minutes'] = min((end-start)/60, stats['samples'])
        stats['healthy_minutes'] = min((end-start)/60, stats['healthy_samples'])
        stats['unobserved_minutes'] = max(0, (end-start)/60-stats['checked_minutes'])
    cases = conn.execute("SELECT id,camera,detected_at,result_json,label FROM security_visual_cases WHERE julianday(detected_at)>=julianday(?,'unixepoch') AND julianday(detected_at)<julianday(?,'unixepoch') ORDER BY id", (start,end)).fetchall()
    events = [{'id':r[0],'camera':r[1],'at':r[2],'verdict':json.loads(r[3] or '{}').get('visual_verdict'),'human_label':r[4]} for r in cases]
    query = 'SELECT request_id,case_id,camera,requested_at,status,decision,responded_at,outcome,deadline FROM security_visual_filter_requests'
    args = ()
    if case_id is not None:
        query += ' WHERE case_id=?'
        args = (case_id,)
    query += ' ORDER BY requested_at DESC LIMIT 100'
    notices = []
    for row in conn.execute(query,args):
        item = dict(zip(('request_id','case_id','camera','requested_at','status','decision','responded_at','outcome','deadline'),row))
        item['delivery_status'] = item['outcome'] or ('unconfirmed' if now > item['deadline'] else 'pending')
        notices.append(item)
    return {'health':health,'night':{'start':dt.datetime.fromtimestamp(start,zone).isoformat(),'end':dt.datetime.fromtimestamp(end,zone).isoformat(),'coverage':coverage,'events':events,'coverage_note':'Muestras cada minuto. Los intervalos sin muestras no tienen cobertura comprobada.'},'notifications':notices}


async def monitor(db_path, profile, stop, base, token):
    import httpx
    conn = sqlite3.connect(db_path, timeout=15)
    schema(conn)
    configs = camera_configs(profile)
    try:
        async with httpx.AsyncClient(timeout=10, headers={'Authorization':'Bearer '+token}) as client:
            while not stop.is_set():
                now = time.time()
                cameras = []
                arming = model_setting(conn,'security_visual.arming').get('cameras',{})
                heartbeat = conn.execute("SELECT value FROM settings WHERE key='security_visual.heartbeat'").fetchone()
                beat = timestamp(heartbeat[0]) if heartbeat else None
                worker_ok = beat is not None and now-beat < 90
                connection_ok = model_setting(conn,'security_visual.connection').get('connected') is True
                async def check(config):
                    errors = []
                    state = 'unknown'
                    image_ok = False
                    frigate_ok = not config.frigate_base_url
                    try:
                        response = await client.get(base+'/api/states/'+config.entity_id)
                        response.raise_for_status()
                        state = response.json()['state']
                        response = await client.get(base+'/api/camera_proxy/'+config.entity_id)
                        response.raise_for_status()
                        image_ok = response.headers.get('content-type','').startswith('image/') and len(response.content)>100
                    except Exception as exc:
                        errors.append('camera:'+type(exc).__name__)
                    if config.frigate_base_url:
                        try:
                            # HA credentials must never be forwarded to Frigate.
                            async with httpx.AsyncClient(timeout=10) as frigate:
                                response = await frigate.get(config.frigate_base_url+'/api/stats')
                                response.raise_for_status()
                                stats = response.json().get('cameras',{})
                                frigate_ok = all(float(stats.get(name,{}).get('camera_fps',0))>0 for name in config.frigate_cameras)
                        except Exception as exc:
                            errors.append('frigate:'+type(exc).__name__)
                    latest = conn.execute('SELECT detected_at,reviewed_at FROM security_visual_cases WHERE camera=? ORDER BY id DESC LIMIT 1',(config.name,)).fetchone()
                    connection_ok = model_setting(conn,'security_visual.connection').get('connected') is True
                    healthy = worker_ok and connection_ok and image_ok and frigate_ok and state not in ('unknown','unavailable')
                    return {'camera':config.name,'entity_id':config.entity_id,'arming':arming.get(config.name,'unknown'),'state':state,'image_ok':image_ok,'frigate_ok':frigate_ok,'worker_ok':worker_ok,'events_connected':connection_ok,'healthy':healthy,'last_event':latest[0] if latest else None,'last_review':latest[1] if latest else None,'errors':errors}
                cameras = await asyncio.gather(*(check(config) for config in configs))
                previous = model_setting(conn,'security_visual.health_incidents')
                for camera in cameras:
                    name = camera['camera']
                    old = previous.get(name,{'failures':0,'notified':False})
                    failures = 0 if camera['healthy'] else old['failures']+1
                    notify = failures>=2 and not old.get('notified')
                    recovered = camera['healthy'] and old.get('notified')
                    notified = old.get('notified',False)
                    if notify or recovered:
                        try:
                            response = await client.post(base+'/api/services/persistent_notification/create',json={'notification_id':'codexon_health_'+name,'title':'Vigilancia recuperada' if recovered else 'Incidencia de vigilancia','message':name+' · '+('Comprobaciones correctas.' if recovered else 'Revisa cámara, Frigate o análisis. Consulta el panel de vigilancia de Codexon.')})
                            response.raise_for_status()
                            notified = notify
                        except httpx.HTTPError:
                            pass
                    previous[name] = {'failures':failures,'notified':notified}
                    conn.execute('INSERT INTO security_health_samples VALUES (?,?,?)',(now,name,json.dumps(camera)))
                conn.execute('DELETE FROM security_health_samples WHERE at<?',(now-31*86400,))
                conn.commit()
                put_setting(conn,'security_visual.health_incidents',previous)
                put_setting(conn,'security_visual.health',{'at':utc_now(),'cameras':cameras,'interval_seconds':60})
                if worker_ok and model_setting(conn, 'security_visual.connection').get('connected'):
                    try:
                        response = await client.post(base + '/api/states/sensor.codexon_ultimo_latido',
                            json={'state': utc_now(), 'attributes': {'friendly_name': 'Codexon último latido', 'device_class': 'timestamp'}})
                        response.raise_for_status()
                    except httpx.HTTPError:
                        pass  # Home Assistant detects missed heartbeats independently.
                with contextlib.suppress(asyncio.TimeoutError):
                    await asyncio.wait_for(stop.wait(),timeout=60)
    finally:
        conn.close()
