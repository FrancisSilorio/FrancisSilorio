#!/usr/bin/env python3
# Updates public repository metrics using only Python's standard library.
import json, os, urllib.request
from pathlib import Path
from collections import Counter

USER = os.getenv("GITHUB_USERNAME", "FrancisSilorio")
TOKEN = os.getenv("GITHUB_TOKEN", "")
ASSETS = Path(__file__).resolve().parents[1] / "assets"

def fetch(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-svg-updater"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.load(response)

def svg(title, lines, height):
    body = "".join(
        '<text x="30" y="%d" fill="#b6ffd0" font-family="monospace" font-size="15">%s</text>' %
        (76 + i * 27, str(line).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
        for i, line in enumerate(lines)
    )
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="%d" viewBox="0 0 1200 %d">'
            '<rect x="1" y="1" width="1198" height="%d" rx="8" fill="#030906" stroke="#00ff66"/>'
            '<text x="30" y="38" fill="#00ff66" font-family="monospace" font-size="19">[ %s ]</text>%s</svg>') % (
                height, height, height-2, title, body)

def main():
    ASSETS.mkdir(exist_ok=True)
    user = fetch("https://api.github.com/users/" + USER)
    repos = fetch("https://api.github.com/users/" + USER + "/repos?per_page=100&sort=updated")
    own = [r for r in repos if not r.get("fork")]
    stars = sum(r.get("stargazers_count", 0) for r in own)
    lines = ["PUBLIC REPOSITORIES : %s" % user.get("public_repos", 0),
             "FOLLOWERS           : %s" % user.get("followers", 0),
             "TOTAL REPOSITORY STARS : %s" % stars]
    (ASSETS / "github-stats.svg").write_text(svg("GITHUB SYSTEM STATS", lines, 160), encoding="utf-8")
    counts = Counter(r["language"] for r in own if r.get("language"))
    lang_lines = ["%s : %s repositories" % x for x in counts.most_common(6)] or ["No language metadata available."]
    (ASSETS / "language-matrix.svg").write_text(svg("LANGUAGE MATRIX", lang_lines, max(130, 78 + len(lang_lines)*27)), encoding="utf-8")
    print("Updated profile SVGs for " + USER)

if __name__ == "__main__":
    main()
