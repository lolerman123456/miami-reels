#!/usr/bin/env python3
"""Post a REAL carousel with a trending song on @getnearapp (owner, Dec 22: "carousels must be carousels, with music, automatic;
use getnear, get the cookie"). The official Graph API can't put music on carousels, so this uses instagrapi
(album_upload_with_music, the app's "music_in_feed" path) logged in with the account's own session cookie.

Secrets (repo settings, never in chat or the repo): IG_SESSIONID (the instagram.com "sessionid" cookie of @getnearapp).
The device ids are derived from the session (uuid5), so every run looks like the same phone without storing anything
(no cache: GitHub caches on a public repo can be read by pull-request workflows).

usage: igcarousel.py --caption-file cap.txt --song "Title|Artist" slide1.jpg slide2.jpg ...
prints one JSON line: {"ok": true, "url": "...", "song": "..."} or {"ok": false, "error": "..."}
"""
import argparse, json, os, re, sys
from pathlib import Path


def out(**k):
    print(json.dumps(k), flush=True)


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", (s or "").lower())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--caption-file", required=True)
    ap.add_argument("--song", default="")
    ap.add_argument("slides", nargs="+")
    a = ap.parse_args()
    sid = (os.environ.get("IG_SESSIONID") or "").strip()
    if not sid:
        return out(ok=False, error="IG_SESSIONID not set")
    from instagrapi import Client
    cl = Client()
    cl.delay_range = [1, 3]
    import uuid, hashlib
    ns = uuid.UUID(hashlib.md5(("near-device:" + sid.split("%3A")[0]).encode()).hexdigest())
    cl.set_uuids({"phone_id": str(uuid.uuid5(ns, "phone")), "uuid": str(uuid.uuid5(ns, "uuid")),
                  "client_session_id": str(uuid.uuid5(ns, "session")), "advertising_id": str(uuid.uuid5(ns, "ad")),
                  "android_device_id": "android-" + hashlib.md5(str(ns).encode()).hexdigest()[:16],
                  "request_id": str(uuid.uuid5(ns, "req")), "tray_session_id": str(uuid.uuid5(ns, "tray"))})
    try:
        cl.login_by_sessionid(sid)
    except Exception as e:
        return out(ok=False, error=f"login failed: {type(e).__name__}: {str(e)[:200]}")
    if cl.username and cl.username.lower() != "getnearapp":
        return out(ok=False, error=f"session belongs to @{cl.username}, not @getnearapp")

    # the song the Graph picker chose ("Title|Artist"); search Instagram's music library for the same track
    track, title, artist = None, "", ""
    if "|" in a.song:
        title, artist = a.song.split("|", 1)
    queries = [f"{title} {artist}".strip()] if title else []
    queries += ["trending"]
    for q in queries:
        try:
            res = cl.search_music(q)
        except Exception as e:
            print(f"  music search '{q}' failed: {e}", file=sys.stderr)
            continue
        for t in res or []:
            tt, ta = getattr(t, "title", ""), getattr(t, "display_artist", "")
            if title and norm(tt).startswith(norm(title).split(" ")[0]) and norm(artist).split(" ")[0] in norm(ta):
                track = t
                break
        if track is None and res and q == "trending":
            track = res[0]
        if track:
            break
    if not track:
        return out(ok=False, error="no matching track in Instagram's music library")

    cap = Path(a.caption_file).read_text()
    try:
        m = cl.album_upload_with_music([Path(p) for p in a.slides], cap, track)
    except Exception as e:
        return out(ok=False, error=f"upload failed: {type(e).__name__}: {str(e)[:300]}")
    code = getattr(m, "code", "")
    out(ok=True, url=f"https://www.instagram.com/p/{code}/" if code else "", song=f"{getattr(track, 'title', '')} — {getattr(track, 'display_artist', '')}",
        audio_id=str(getattr(track, "id", "") or ""))


if __name__ == "__main__":
    main()
