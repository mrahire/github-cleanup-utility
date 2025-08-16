# cleanup/config.py
import os

# ---------- Org & Repo Selection ----------
ORG_NAME = os.getenv("ORG_NAME", "your-org")
INCLUDE_REPOS = [r.strip() for r in os.getenv("INCLUDE_REPOS", "").split(",") if r.strip()]  # optional allowlist
EXCLUDE_REPOS = [r.strip() for r in os.getenv("EXCLUDE_REPOS", "").split(",") if r.strip()]  # optional blocklist

# ---------- Time-based Rules (in days) ----------
# PRs
PR_STALE_DAYS = int(os.getenv("PR_STALE_DAYS", "14"))     # mark stale after X days
PR_CLOSE_DAYS = int(os.getenv("PR_CLOSE_DAYS", "30"))     # close after X days

# Branches
BRANCH_REMINDER_DAYS = int(os.getenv("BRANCH_REMINDER_DAYS", "14"))  # reminder after X days
BRANCH_DELETE_DAYS = int(os.getenv("BRANCH_DELETE_DAYS", "30"))      # delete after X days

# ---------- Exemptions ----------
# Branches that should never be deleted (supports simple wildcards with fnmatch)
EXEMPT_BRANCHES = [p.strip() for p in os.getenv("EXEMPT_BRANCHES", "main,master,develop,release/*").split(",") if p.strip()]

# ---------- Notifications ----------
EMAIL_FROM = os.getenv("EMAIL_FROM", "noreply@yourorg.com")
EMAIL_TO = [e.strip() for e in os.getenv("EMAIL_TO", "dev-team@yourorg.com").split(",") if e.strip()]

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.yourserver.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")

# ---------- Execution ----------
DRY_RUN = os.getenv("DRY_RUN", "0") in ("1", "true", "True")
LOG_FILE = os.getenv("LOG_FILE", "cleanup_audit.log")
