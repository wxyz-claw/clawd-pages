"""Read-only review of one X Digest edition. Never print matched content."""
import argparse
import html
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
SIGNALS = {
    "local path": r"(?:/Users/|(?<!\w)/home/|/var/folders/|file:/+|[a-z]:[/\\]Users[/\\])[^/\s<>]+",
    "contact": r"[\w.+-]+@[\w-]+(?:\.[a-zA-Z]{2,})+|(?:mailto:|tel:)\S+",
    "private field": r"""\b(?:account_id|reader_id|private_message|personal_notes|bookmark_ids|interest_score|session_id|user_email|phone_number|home_address|private_profile|real_name|local_username|cookie|api_key|access_token|refresh_token|authorization|password|client_secret)["']?\s*[:=]""",
    "credential": r"\bBearer\s+[\w.-]{12,}|-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT.parent, stderr=subprocess.PIPE)


def scan(text):
    for _ in range(2):
        text = unquote(html.unescape(text)).replace(r"\/", "/")
    # Public URL routes and automated commit credits are legitimate attribution.
    text = re.sub(r"(https?://[^\s<>\"'?#]+?)/home/", r"\1/web-home/", text, flags=re.I)
    text = re.sub(r"(?i)co-authored-by:\s+(?:Claude|Codex)(?: [A-Za-z]{1,16})?\s+"
                  r"<noreply@(?:anthropic|openai)\.com>", "", text)
    for reason, pattern in SIGNALS.items():
        if re.search(pattern, text, re.I):
            return reason


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate field")
    return result


def check(slot, staged):
    if not re.fullmatch(r"digest-\d{4}-\d\d-\d\d-\d{4}\.html", slot):
        return "invalid edition name"
    names = {slot, "digest.json", "index.html", "archive.html", "_latest_filename.txt"}
    changed = git("diff", "--cached", "--no-renames", "--name-only", "-z", "HEAD")
    expected = {"x-digest/" + f for f in names} if staged else set()
    if set(changed.decode().split("\0")[:-1]) != expected:
        return "unexpected staged set"
    files = {}
    for name in sorted(names):
        if staged:
            path = "x-digest/" + name
            if not git("ls-files", "-s", "--", path).startswith(b"100644 "):
                return "unexpected file mode"
            data = git("show", ":" + path)
        else:
            path = ROOT / name
            if path.is_symlink() or not path.is_file():
                return "missing or unsafe input"
            data = path.read_bytes()
        files[name] = text = data.decode()
        if name == "digest.json":
            payload = json.loads(text, object_pairs_hook=unique_fields)
            if not isinstance(payload, dict) or not payload.get("sections"):
                return "incomplete digest"
            text += "\n" + json.dumps(payload, ensure_ascii=False)
        reason = scan(text)
        if reason:
            return f"{name} ({reason})"
    if files["_latest_filename.txt"].strip() != slot or files[slot] != files["index.html"] or not files[slot]:
        return "edition, index or pointer mismatch"
    if not re.search(r"""href=["'](?:\./)?""" + re.escape(slot) + r"""["']""", files["archive.html"]):
        return "archive link missing"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", help="digest-YYYY-MM-DD-HHMM.html")
    parser.add_argument("--staged", action="store_true", help="read the Git index instead of disk")
    args = parser.parse_args()
    try:
        problem = check(args.edition, args.staged)
    except (ValueError, OSError, subprocess.CalledProcessError):
        problem = "malformed or unavailable input"
    if problem:
        raise SystemExit("Review required: " + problem)
    print("PASS: edition preflight", "(staged)" if args.staged else "(working tree)")
