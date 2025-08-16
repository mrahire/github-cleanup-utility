# cleanup/state_manager.py
import json, os

STATE_FILE = "state.json"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            try:
                return json.load(f)
            except Exception:
                pass
    return {"prs": {}, "branches": {}}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

def get_status(state, bucket, key):
    return state.get(bucket, {}).get(key)

def set_status(state, bucket, key, status):
    state.setdefault(bucket, {})[key] = status
