# cleanup/notifier.py
from cleanup import email_utils

def send_pr_stale_reminder(name, repo, last_updated, action_date, days_inactive):
    email_utils.reminder("Pull Request", name, repo, last_updated, "closed", action_date, days_inactive)

def send_pr_closed(name, repo, last_updated):
    email_utils.completion("Pull Request", name, repo, last_updated, "closed")

def send_branch_reminder(name, repo, last_updated, action_date, days_inactive):
    email_utils.reminder("Branch", name, repo, last_updated, "deleted", action_date, days_inactive)

def send_branch_deleted(name, repo, last_updated):
    email_utils.completion("Branch", name, repo, last_updated, "deleted")
