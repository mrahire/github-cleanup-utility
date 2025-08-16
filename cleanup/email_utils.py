# cleanup/email_utils.py
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from cleanup import config

def _send(subject, body, to_emails=None):
    if to_emails is None:
        to_emails = config.EMAIL_TO

    msg = MIMEMultipart()
    msg['From'] = config.EMAIL_FROM
    msg['To'] = ", ".join(to_emails)
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    if not config.SMTP_SERVER:
        print("[email] SMTP disabled (no server). Would send:", subject)
        return

    try:
        with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
            server.starttls()
            if config.SMTP_USER:
                server.login(config.SMTP_USER, config.SMTP_PASS)
            server.sendmail(config.EMAIL_FROM, to_emails, msg.as_string())
        print(f"[email] sent: {subject}")
    except Exception as e:
        print(f"[email] failed: {e}")

def reminder(item_type, name, repo, last_updated, action_word, action_date, days_inactive):
    subject = f"⏳ Reminder: Pending Action on GitHub {item_type} – {name}"
    body = f"""Hello Team,

This is a reminder that the following GitHub {item_type} has been inactive for {days_inactive} days:

- {item_type} Name: {name}
- Repository: {repo}
- Last Updated: {last_updated}

📌 Action Scheduled:
This {item_type} will be automatically {action_word} on {action_date}, unless updated or activity is detected.

If this {item_type} is still required:
✅ Please update, rebase, or add a comment to keep it active.

Otherwise, it will be automatically {action_word} as per our repository cleanup policy.

Regards,
GitHub Cleanup Utility
(Automated Notification)
"""
    _send(subject, body)

def completion(item_type, name, repo, last_updated, action_completed):
    subject = f"✅ GitHub {item_type} {action_completed} – {name}"
    body = f"""Hello Team,

The following GitHub {item_type} has been automatically {action_completed} due to inactivity:

- {item_type} Name: {name}
- Repository: {repo}
- Last Updated: {last_updated}

This action is part of our standard repository hygiene process to reduce clutter and improve maintainability.

📌 If this {item_type} is still needed:
Please recreate the branch or open a new pull request.

Regards,
GitHub Cleanup Utility
(Automated Notification)
"""
    _send(subject, body)
