# Installation

1. Create a **public** repository named exactly your GitHub username (for example `octocat/octocat`).
2. Copy `README.md`, `assets/`, `.github/workflows/contributions.yml`, and `scripts/update_profile.py` into it.
3. Replace every `YOUR_*` placeholder in `README.md`. Replace or remove the sample project rows; they are deliberately not real projects.
4. In **Settings → Actions → General**, allow workflows to write repository contents.
5. Optional contribution data: create a personal access token compatible with GitHub GraphQL user contribution queries (classic token with `read:user` is the compatible option). Add it as repository secret `GH_PROFILE_TOKEN` under **Settings → Secrets and variables → Actions**. Never commit the token.
6. Run **Actions → Refresh profile telemetry → Run workflow**. It also runs daily at 04:17 UTC.
7. Check the generated SVGs in `assets/` and confirm the profile README renders.

## Data integrity
- Account age comes from `users/{username}.created_at`.
- Public repository count and stars come from the public REST API; forks are excluded.
- Language shares are weighted by language bytes returned by each repository's Languages API.
- Contributions and current streak come from the authenticated GraphQL contribution calendar. If the token is absent or the query fails, the panel displays `UNAVAILABLE`.
- Contributions reflect GitHub's contribution rules; they are not inferred from commits or third-party streak estimates.
