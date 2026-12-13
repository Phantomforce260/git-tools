import sys
from mod import err, git, git_auth, repo_root

if repo_root()[0] != 0:
    err("Not inside a Git repository. Aborting.")

remote_url: str = git("remote get-url origin")[1]
args = " ".join(sys.argv[1:])

git(f"-c {git_auth(remote_url)} push {args}", stream=True)
