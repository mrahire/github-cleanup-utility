# cleanup/rules.py
def summarize_pr_for_comment(pr, inactive_days, policy_text=None):
    title = pr.get("title", "").strip() or "Untitled"
    body = (pr.get("body") or "").strip().replace("\r", " ").replace("\n", " ")
    snippet = (body[:200] + ("…" if len(body) > 200 else "")) if body else "No description provided."
    reason = f"Closing as stale after {inactive_days} days without activity."
    policy = f" {policy_text}" if policy_text else ""
    summary = (
        f"**Automated cleanup**: {reason}{policy}\n\n"
        f"**PR**: {title}\n"
        f"**Summary**: {snippet}"
    )
    return summary
