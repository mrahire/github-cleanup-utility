# cleanup/github_api.py
import os, requests
from urllib.parse import quote

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")

def _headers():
    h = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "github-cleanup-utility"
    }
    if GITHUB_TOKEN:
        h["Authorization"] = f"token {GITHUB_TOKEN}"
    return h

def _get(url, params=None):
    resp = requests.get(url, headers=_headers(), params=params or {})
    resp.raise_for_status()
    return resp

def _patch(url, json=None):
    resp = requests.patch(url, headers=_headers(), json=json or {})
    resp.raise_for_status()
    return resp

def _post(url, json=None):
    resp = requests.post(url, headers=_headers(), json=json or {})
    resp.raise_for_status()
    return resp

def _delete(url):
    resp = requests.delete(url, headers=_headers())
    # 204 success, 404 not found (treat as success for idempotency)
    if resp.status_code not in (200, 202, 204, 404):
        resp.raise_for_status()
    return resp

def list_org_repos(org):
    url = f"https://api.github.com/orgs/{org}/repos"
    params = {"per_page": 100, "type": "all", "sort": "full_name"}
    repos = []
    while url:
        r = _get(url, params=params)
        data = r.json()
        for repo in data:
            repos.append({"full_name": repo["full_name"], "default_branch": repo.get("default_branch", "main"), "archived": repo.get("archived", False)})
        url = r.links.get("next", {}).get("url")
        params = None
    return repos

def get_repo(repo_full_name):
    url = f"https://api.github.com/repos/{repo_full_name}"
    return _get(url).json()

def list_pull_requests(repo_full_name, state="open"):
    url = f"https://api.github.com/repos/{repo_full_name}/pulls"
    params = {"state": state, "per_page": 100}
    prs = []
    while url:
        r = _get(url, params=params)
        data = r.json()
        prs.extend(data)
        url = r.links.get("next", {}).get("url")
        params = None
    return prs

def comment_on_pr(repo_full_name, pr_number, body):
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{pr_number}/comments"
    return _post(url, json={"body": body}).json()

def close_pr(repo_full_name, pr_number):
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}"
    return _patch(url, json={"state": "closed"}).json()

def list_branches(repo_full_name):
    url = f"https://api.github.com/repos/{repo_full_name}/branches"
    params = {"per_page": 100}
    branches = []
    while url:
        r = _get(url, params=params)
        data = r.json()
        branches.extend(data)
        url = r.links.get("next", {}).get("url")
        params = None
    return branches

def get_commit_by_url(commit_url):
    r = _get(commit_url)
    return r.json()

def delete_branch(repo_full_name, branch_name):
    # DELETE /repos/{owner}/{repo}/git/refs/heads/{branch}
    encoded = quote(branch_name, safe="/")  # keep slashes for ref path
    url = f"https://api.github.com/repos/{repo_full_name}/git/refs/heads/{encoded}"
    return _delete(url)
