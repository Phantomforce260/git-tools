import os
from mod import err, git, repo_root

GREEN = "\033[0;32m"
YELLOW = "\033[0;33m"
RED = "\033[0;31m"
NC = "\033[0m"

SECTIONS = (
    ("Added Files", GREEN, "+", "A"),
    ("Modified Files", YELLOW, "~", "M"),
    ("Deleted Files", RED, "-", "D")
)

rc, root = repo_root()
if rc != 0:
    err("Not inside a Git repository. Aborting.")

repo_name: str = os.path.basename(root)
os.chdir(root)
branch_name: str = (
    git("symbolic-ref --short HEAD")[1]
    or git("rev-parse --short HEAD")[1]
)
if not branch_name:
    err("Failed to determine repository branch.")

if git("add .")[0] != 0:
    err("git add failed. Aborting.")

status = git("status --porcelain -M")
if status[0] != 0:
    err("git status failed. Aborting.")

buckets: dict[str, list[str]] = {marker: [] for marker in "AMD"}
for line in status[1].splitlines():
    if not line.strip():
        continue
    code, entry = line[:2], line[3:]
    if code.startswith("R"):
        old, sep, new = entry.partition(" -> ")
        if sep and " -> " not in new:
            buckets["M"].append(f"{old} --> {new}")
    elif marker := next((m for m in "AMD" if m in code), None):
        buckets[marker].append(entry)

if git("restore --staged .")[0] != 0:
    err("git restore failed. Aborting.")

print(f"{repo_name} ({branch_name})")
for title, color, symbol, marker in SECTIONS:
    entries = buckets[marker]
    print(f"    {len(entries)} {color}{title}:{NC}")
    print(
        "\n".join(f"        {symbol} {entry}" for entry in entries)
        or "        (none)"
    )
