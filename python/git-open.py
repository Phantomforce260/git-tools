import subprocess
from mod import err, git, repo_root

BROWSER = "xdg-open"

if repo_root()[0] != 0:
    err("Not inside a Git repository. Aborting.")

remote_url: str = git("remote get-url origin")[1]
browser_url = str()

if remote_url.startswith("https://"):
    browser_url = remote_url
elif remote_url.startswith("ssh://"):
    components = remote_url.split("/")
    domain = components[2]
    user_org = components[3]
    repo = components[4]

    if "lunarflame.dev" in domain:
        domain = "git.lunarflame.dev"

    if repo.endswith(".git"):
        repo = repo[:-4]

    browser_url = f"https://{domain}/{user_org}/{repo}"

print(f"Opening {browser_url}...")
try:
    subprocess.run(f"{BROWSER} {browser_url}".split(), check=True, timeout=3)
except subprocess.CalledProcessError as e:
    err(f"Could not open url: {e.stderr}")
