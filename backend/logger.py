import json, os
from datetime import datetime
from threading import Lock

LOG_DIR = "logs"
PERSON_LOG = f"{LOG_DIR}/person_logs.json"
SENSOR_LOG = f"{LOG_DIR}/sensor_logs.json"

os.makedirs("logs/snapshots", exist_ok=True)

lock = Lock()

def safe_load(path):
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r") as f:
            return json.load(f)
    except:
        return []   # <-- prevents crash

def safe_write(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

def log_person_event(identity, room, snapshot):
    with lock:
        logs = safe_load(PERSON_LOG)
        logs.append({
            "time": datetime.now().isoformat(),
            "person": identity,
            "room": room,
            "snapshot": snapshot
        })
        safe_write(PERSON_LOG, logs)

def log_sensor_event(state, value):
    with lock:
        logs = safe_load(SENSOR_LOG)
        logs.append({
            "time": datetime.now().isoformat(),
            "state": state,
            "value": value
        })
        safe_write(SENSOR_LOG, logs)

def get_person_logs():
    return safe_load(PERSON_LOG)

def get_sensor_logs():
    return safe_load(SENSOR_LOG)
