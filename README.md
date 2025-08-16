# GitHub Cleanup Utility (Professional Edition)

## 🚀 Why this Utility?

### GitHub Limitations
#### Pull Requests (PRs)
- ❌ No built-in **auto-close** after inactivity.
- ✅ GitHub provides the **Stale Bot** (Probot app) or GitHub Actions workflows, 
  but these must be configured per repo/org.
- ⚠️ This makes it harder to enforce **org-wide PR cleanup policies**.

#### Branches
- ✅ GitHub can auto-delete a branch **after it’s merged**.
- ❌ GitHub **does not auto-delete unmerged inactive branches**.
- ⚠️ Leads to "branch sprawl" in large orgs.

### Bitbucket Comparison
- Bitbucket provides **built-in cleanup settings** for PRs and branches.
- GitHub requires **custom automation**.

---

## ✅ Features of This Utility
- **Pull Requests (PRs)**
  - Mark stale after 14 days inactivity (configurable).
  - Auto-close after 30 days inactivity (configurable).
  - Reminder + closure emails.
  - Closure comment on PR with summary.
  - Audit logging.

- **Branches**
  - Reminder after 14 days inactivity (configurable).
  - Auto-delete after 30 days inactivity (configurable).
  - Exempt branch patterns (e.g. `main`, `develop`, `release/*`).
  - Reminder + deletion emails.
  - Audit logging.

- **Professional Enhancements**
  - 📧 Professional email templates with PR/branch names.
  - 📝 Audit logging (`cleanup_audit.log`) for compliance tracking.
  - ⚠️ Exemption list for protected branches.
  - 🔄 Dry-run mode for safe testing.
  - 🧩 Can be run as a standalone utility or bundled within larger apps.

---

## ⚙️ Configuration
All rules configurable in `cleanup/config.py` or via environment variables.

---

## 🔧 How to Use (GitHub Actions)
1. Create a repo (e.g. `github-cleanup-utility`) and push these files.
2. Configure `cleanup/config.py` (org, thresholds, emails) or set env vars.
3. Add repo secrets **Settings → Secrets and variables → Actions**:
   - `GITHUB_TOKEN` (GitHub default token works for the repository; for org-wide, use a PAT with `repo` + `read:org`).
   - `SMTP_USER`, `SMTP_PASS` (email credentials).
   - Optionally: `ORG_NAME`, `EMAIL_FROM`, `EMAIL_TO` (comma-separated), etc.
4. The provided workflow `.github/workflows/cleanup.yml` runs daily at 01:00 UTC.

---

## 🧪 Dry Run
Set `DRY_RUN=True` in `config.py` or export env `DRY_RUN=1` to simulate all actions (no PR closes or branch deletions).

---

## 🧩 Bundle with Your AI Test Automation App
- Add this as a **git submodule**:
  ```bash
  git submodule add https://github.com/your-org/github-cleanup-utility tools/github-cleanup
  ```
- Or vendor the `cleanup/` package and call from your pipeline:
  ```python
  from cleanup.main import run
  run()
  ```
- Expose a CLI step in your CI/CD to run post-tests and keep repos clean.

---

## 📜 License & Ownership
Internal tooling. Adjust notices to match your organization’s policy.
