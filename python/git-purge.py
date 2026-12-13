import os
import sys
from pathlib import Path

from mod import err, git, repo_root

rc, root = repo_root()
if rc != 0:
    err("Not inside a Git repository. Aborting.")

root = root.strip()
print(root)

repo_name = Path(root).name
if not repo_name:
    err("Failed to determine repository name.")

cwd = Path.cwd()
os.chdir(root)

force = "-y" in sys.argv[1:]
file_args = [a for a in sys.argv[1:] if a != "-y"]

paths: list[str] = []
head_files: set[str] = set()
index_files: set[str] = set()
if file_args:
    root_path = Path(root).resolve()
    for arg in file_args:
        resolved = (cwd / arg).resolve()
        try:
            rel = resolved.relative_to(root_path).as_posix()
        except ValueError:
            err(f"{arg} is outside the repository.")
        if resolved.is_dir():
            err(f"{arg} is a directory.")
        if rel not in paths:
            paths.append(rel)

    has_head = git("rev-parse --verify --quiet HEAD")[0] == 0
    if has_head:
        head_files = set(git("ls-tree -r --name-only -z HEAD")[1].split("\0"))
    index_files = set(git("ls-files -z")[1].split("\0"))
    for rel in paths:
        if rel not in head_files and rel not in index_files and not (root_path / rel).exists():
            err(f"{rel} does not match any file in the repository.")

if not force:
    if paths:
        print(f"This will permanently discard ALL uncommitted changes from {repo_name} to:")
        for rel in paths:
            print(f"    {rel}")
    else:
        print(f"This will permanently discard ALL uncommitted changes from {repo_name}.")
    try:
        answer = input("Are you sure? [y/N]: ")
    except EOFError:
        answer = ""
    if answer.strip().lower() != "y":
        print("Aborted.")
        exit(0)

if paths:
    for rel in paths:
        if rel in head_files:
            cmd = f'restore --staged --worktree --source=HEAD -- "{rel}"'
        elif rel in index_files:
            cmd = f'rm -f -- "{rel}"'
        else:
            cmd = f'clean -fd -- "{rel}"'
        if git(cmd, stream=True)[0] != 0:
            err(f"Failed to purge {rel}.")
    print("Changes removed.")
else:
    if git("rev-parse --verify --quiet HEAD")[0] == 0:
        if git("reset --hard HEAD", stream=True)[0] != 0:
            err("Failed to reset repository.")
    else:
        if git("read-tree --empty")[0] != 0:
            err("Failed to clear index.")

    if git("clean -fd", stream=True)[0] != 0:
        err("Failed to clean repository.")
    print("Changes removed.")
