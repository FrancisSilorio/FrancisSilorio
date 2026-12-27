# France Silorio — Cyberpunk Green + Phosphor Terminal

This ZIP combines a green-neon cyberpunk outer theme with the Phosphor Terminal panel embedded in the profile README.

## Install
1. Extract the ZIP.
2. Open `FrancisSilorio/FrancisSilorio` on GitHub.
3. Back up your current README and assets folder.
4. Copy this package's contents into the profile repository, preserving folder structure.
5. Commit and push.
6. Open GitHub Actions and run **Update profile graphics** once.

## Included
- `README.md`: combined profile layout.
- `assets/cyberpunk-green-header.svg`: green neon hero.
- `assets/phosphor-terminal.svg`: terminal interface.
- `assets/cyberpunk-green-footer.svg`: matching footer.
- `assets/github-stats.svg`, `assets/language-matrix.svg`, `assets/contribution-grid.svg`: local graphic resources.
- `scripts/update_profile.py`: refreshes public repo and language stats using Python's standard library.
- `.github/workflows/update-profile.yml`: scheduled/manual updater.

## Security
The workflow uses the built-in `GITHUB_TOKEN` with `contents: write`. It does not require a personal access token. Never paste a personal token into the README or source files.

## Notes
GitHub READMEs support Markdown and embedded SVG images, not arbitrary CSS or JavaScript. Visual effects are drawn inside the SVGs. The contribution panel is an honest placeholder until a GraphQL-based calendar is configured.
