# cleanup/main.py
import datetime
from dateutil import parser
from fnmatch import fnmatch
from cleanup import config, github_api, state_manager, notifier, rules, audit_utils

def _utcnow():
    return datetime.datetime.utcnow()

def _days_since(dt_str):
    dt = parser.parse(dt_str)
    if dt.tzinfo:
        dt = dt.astimezone(datetime.timezone.utc).replace(tzinfo=None)
    return (_utcnow() - dt).days

def _iso_in_days(days):
    return (_utcnow() + datetime.timedelta(days=days)).strftime("%Y-%m-%d")

def _should_include_repo(repo_full_name, include_list, exclude_list):
    if include_list and repo_full_name not in include_list:
        return False
    if repo_full_name in exclude_list:
        return False
    return True

def _branch_exempt(name):
    from cleanup import config as cfg
    for pattern in cfg.EXEMPT_BRANCHES:
        if fnmatch(name, pattern):
            return True
    return False

def run():
    state = state_manager.load_state()
    repos = github_api.list_org_repos(config.ORG_NAME)

    for repo_info in repos:
        repo = repo_info["full_name"]
        if repo_info.get("archived"):
            continue
        if not _should_include_repo(repo, config.INCLUDE_REPOS, config.EXCLUDE_REPOS):
            continue

        default_branch = repo_info.get("default_branch", "main")

        # ---- PRs ----
        open_prs = github_api.list_pull_requests(repo, state="open")
        for pr in open_prs:
            pr_number = pr["number"]
            pr_title = pr.get("title", f"PR #{pr_number}")
            last_updated = pr["updated_at"]
            inactive = _days_since(last_updated)
            pr_key = f"{repo}#PR#{pr_number}"

            # stale reminder
            if inactive >= config.PR_STALE_DAYS and state_manager.get_status(state, "prs", pr_key) is None:
                action_date = _iso_in_days(config.PR_CLOSE_DAYS - inactive)
                notifier.send_pr_stale_reminder(pr_title, repo, last_updated, action_date, inactive)
                audit_utils.log("REMINDER", "PR", pr_title, repo, f"number={pr_number} inactive={inactive}d action_date={action_date}")
                state_manager.set_status(state, "prs", pr_key, {"status": "stale_notified", "notified_at": _utcnow().isoformat()})

            # close after threshold
            if inactive >= config.PR_CLOSE_DAYS:
                status = state_manager.get_status(state, "prs", pr_key)
                if not status or status.get("status") not in ("stale_notified", "closed"):
                    # If no reminder recorded, still proceed but mark reason
                    audit_utils.log("WARN", "PR", pr_title, repo, "closing without prior reminder state")
                if not config.DRY_RUN:
                    github_api.close_pr(repo, pr_number)
                    comment = rules.summarize_pr_for_comment(pr, inactive_days=inactive, policy_text=f"(Policy: stale>{config.PR_STALE_DAYS}d, close>{config.PR_CLOSE_DAYS}d)")
                    github_api.comment_on_pr(repo, pr_number, comment)
                notifier.send_pr_closed(pr_title, repo, last_updated)
                audit_utils.log("CLOSE", "PR", pr_title, repo, f"number={pr_number} inactive={inactive}d")
                state_manager.set_status(state, "prs", pr_key, {"status": "closed", "closed_at": _utcnow().isoformat()})

        # ---- Branches ----
        branches = github_api.list_branches(repo)
        for br in branches:
            name = br["name"]
            if name == default_branch or br.get("protected") or _branch_exempt(name):
                continue

            # Fetch last commit date via commit URL
            commit_url = br.get("commit", {}).get("url")
            if not commit_url:
                continue
            commit = github_api.get_commit_by_url(commit_url)
            commit_date = commit.get("commit", {}).get("committer", {}).get("date") or commit.get("commit", {}).get("author", {}).get("date")
            if not commit_date:
                continue

            inactive = _days_since(commit_date)
            br_key = f"{repo}#BRANCH#{name}"

            # reminder
            if inactive >= config.BRANCH_REMINDER_DAYS and state_manager.get_status(state, "branches", br_key) is None:
                action_date = _iso_in_days(config.BRANCH_DELETE_DAYS - inactive)
                notifier.send_branch_reminder(name, repo, commit_date, action_date, inactive)
                audit_utils.log("REMINDER", "BRANCH", name, repo, f"inactive={inactive}d action_date={action_date}")
                state_manager.set_status(state, "branches", br_key, {"status": "reminder_sent", "notified_at": _utcnow().isoformat()})

            # delete after threshold
            if inactive >= config.BRANCH_DELETE_DAYS:
                status = state_manager.get_status(state, "branches", br_key)
                if not status or status.get("status") not in ("reminder_sent", "deleted"):
                    audit_utils.log("WARN", "BRANCH", name, repo, "deleting without prior reminder state")
                if not config.DRY_RUN:
                    github_api.delete_branch(repo, name)
                notifier.send_branch_deleted(name, repo, commit_date)
                audit_utils.log("DELETE", "BRANCH", name, repo, f"inactive={inactive}d")
                state_manager.set_status(state, "branches", br_key, {"status": "deleted", "deleted_at": _utcnow().isoformat()})

    state_manager.save_state(state)

if __name__ == "__main__":
    run()
