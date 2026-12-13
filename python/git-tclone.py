import sys
from mod import err, git, git_auth

if len(sys.argv) < 2:
    err("Usage: git tclone <repository-name>")

repo = sys.argv[1]
args = " ".join(sys.argv[2:])

if not (repo.startswith("https") or repo.startswith("ssh")):
    repo = f"https://git.lunarflame.dev/{repo}"

git(f"-c {git_auth(repo)} clone {repo} {args}", stream=True)
