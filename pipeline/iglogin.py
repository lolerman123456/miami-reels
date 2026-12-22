#!/usr/bin/env python3
"""One-time phone-app login for @getnearapp (owner, Dec 22: carousels with trending music need the account's own login).

Secrets: IG_USERNAME, IG_PASSWORD. The logged-in device + session are saved ENCRYPTED in state/ig-session.enc
(AES-256 via openssl, key = IG_PASSWORD + the OPENAI_API_KEY secret, so a weak password alone can't open it), so later runs reuse the same device instead of logging in again.
If Instagram asks for a security code (email/SMS challenge or 2FA), the job waits up to 20 minutes for
requests/igcode.json {"code": "123456", "at": "..."} to be committed (the owner tells Claude the code in chat).

Shared with igcarousel.py: get_client() returns a logged-in instagrapi Client or raises.
"""
import base64, json, os, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENC = ROOT / "state" / "ig-session.enc"
REPO = "lolerman123456/miami-reels"


def _crypt(data: bytes, decrypt: bool) -> bytes:
    pw = os.environ["IG_PASSWORD"] + "|" + os.environ.get("OPENAI_API_KEY", "")
    args = ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-salt", "-pass", "env:IGPW"]
    if decrypt:
        args.append("-d")
    r = subprocess.run(args, input=data, capture_output=True, env={**os.environ, "IGPW": pw})
    if r.returncode:
        raise RuntimeError("session file could not be " + ("decrypted" if decrypt else "encrypted"))
    return r.stdout


def load_settings():
    if not ENC.exists():
        return None
    try:
        return json.loads(_crypt(base64.b64decode(ENC.read_text()), True))
    except Exception:
        return None


def save_settings(cl):
    ENC.parent.mkdir(parents=True, exist_ok=True)
    ENC.write_text(base64.b64encode(_crypt(json.dumps(cl.get_settings()).encode(), False)).decode() + "\n")


def _wait_code(started: float) -> str:
    """poll requests/igcode.json on main (GitHub API, no cache) for a code committed after this run started"""
    tok = os.environ.get("GH_TOKEN", "")
    print("  Instagram asked for a security code: waiting up to 20 min for requests/igcode.json", flush=True)
    for _ in range(80):
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/contents/requests/igcode.json?ref=main",
                                         headers={"Accept": "application/vnd.github.raw", **({"Authorization": f"Bearer {tok}"} if tok else {})})
            j = json.loads(urllib.request.urlopen(req, timeout=20).read())
            at = j.get("at", "")
            from datetime import datetime
            if j.get("code") and at and datetime.fromisoformat(at.replace("Z", "+00:00")).timestamp() > started - 60:
                print("  got the code", flush=True)
                return str(j["code"]).strip()
        except Exception:
            pass
        time.sleep(15)
    raise RuntimeError("no security code arrived within 20 minutes")


def get_client(interactive=False):
    from instagrapi import Client
    from instagrapi.exceptions import TwoFactorRequired
    user, pw = os.environ.get("IG_USERNAME", "").strip(), os.environ.get("IG_PASSWORD", "")
    if not user or not pw:
        raise RuntimeError("IG_USERNAME / IG_PASSWORD not set")
    started = time.time()
    cl = Client()
    cl.delay_range = [1, 3]
    s = load_settings()
    if s:
        cl.set_settings(s)
    else:  # Dec 22 (owner: "through Miami"): a US phone on New York time, like the account's real activity
        cl.set_locale("en_US"); cl.set_country("US"); cl.set_country_code(1); cl.set_timezone_offset(-5 * 3600)
    if interactive:
        cl.challenge_code_handler = lambda username, choice: _wait_code(started)
    try:
        cl.login(user, pw)
    except TwoFactorRequired:
        if not interactive:
            raise RuntimeError("Instagram wants a 2FA code: run the login job (requests/iglogin.json)")
        cl.login(user, pw, verification_code=_wait_code(started))
    if s:  # an old saved session can be dead; check it, log in fresh once if so
        try:
            cl.account_info()
        except Exception:
            if not interactive:
                raise RuntimeError("saved session expired: run the login job (requests/iglogin.json)")
            cl = Client(); cl.delay_range = [1, 3]
            cl.set_locale("en_US"); cl.set_country("US"); cl.set_country_code(1); cl.set_timezone_offset(-5 * 3600)
            cl.challenge_code_handler = lambda username, choice: _wait_code(started)
            try:
                cl.login(user, pw)
            except TwoFactorRequired:
                cl.login(user, pw, verification_code=_wait_code(started))
    save_settings(cl)
    return cl


if __name__ == "__main__":
    try:
        cl = get_client(interactive=True)
        print(f"  logged in as @{cl.username}; session saved (encrypted) to state/ig-session.enc", flush=True)
    except Exception as e:
        print(f"  login failed: {type(e).__name__}: {str(e)[:300]}", flush=True)
        # Dec 22: Instagram may answer with a "tap the matching number" approval; print any short numbers it sends (no tokens)
        try:
            import re as _re
            lj = json.dumps(getattr(e, "response", None).json() if getattr(e, "response", None) is not None else {})
            keys = sorted(set(_re.findall(r'"([a-z_]*(?:number|code|approval|challenge|step)[a-z_]*)"', lj)))
            nums = _re.findall(r'"[a-z_]*number[a-z_]*"\s*:\s*"?(\d{1,3})"?', lj)
            print(f"  Instagram response fields: {keys[:20]}", flush=True)
            if nums:
                print(f"  NUMBER TO TAP ON THE PHONE: {nums[0]}", flush=True)
        except Exception:
            pass
        sys.exit(1)
