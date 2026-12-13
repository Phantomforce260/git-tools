import os
import shlex
import base64
import subprocess
from dotenv import load_dotenv

load_dotenv()

PATH = "/home/adrian/.config/git-tools"

GITEA_USERNAME = os.getenv("GITEA_USER")
GITEA_PASSWORD = os.getenv("GITEA_PW")

GITHUB_USER = os.getenv("GITHUB_USER")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

GITEA_URL = "git.lunarflame.dev"


def err(msg: str):
    print(msg)
    exit(1)


def git_auth(repo: str) -> str:
    cond = GITEA_URL in repo
    user = GITEA_USERNAME if cond else GITHUB_USER
    pswd = GITEA_PASSWORD if cond else GITHUB_TOKEN
    login_key = base64.b64encode(f"{user}:{pswd}".encode()).decode()

    return f"\"http.extraHeader=Authorization: Basic {login_key}\""


def git(cmd: str, stream: bool = False) -> tuple[int, str]:
    args = shlex.split(f"git {cmd}")
    if stream:
        result = subprocess.run(args, text=True)
        return result.returncode, ""
    result = subprocess.run(args, capture_output=True, text=True)
    return result.returncode, result.stdout.strip()


def repo_root() -> tuple[int, str]:
    return git("rev-parse --show-toplevel")
