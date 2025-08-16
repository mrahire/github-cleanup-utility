# cleanup/audit_utils.py
from datetime import datetime
from cleanup import config

def log(action, item_type, name, repo, details=""):
    ts = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    line = f"[{ts}] ACTION={action} TYPE={item_type} NAME={name} REPO={repo} DETAILS={details}\n"
    with open(config.LOG_FILE, "a") as f:
        f.write(line)
    print(line.strip())
