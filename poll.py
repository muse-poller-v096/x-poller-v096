import json, urllib.request, base64

USER = base64.b64decode("bWVydW1vcnVfY3Y=").decode()

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; poller/1.0)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        if r.status == 204:
            return None
        return json.load(r)

def main():
    try:
        state = json.load(open("state.json"))
    except Exception:
        state = {"last_id": 2138267243138203914, "statuses": 31}
    last = state["last_id"]
    since = (last >> 22) // 1000 + 1288834974
    new = []
    try:
        data = fetch(f"https://api.fxtwitter.com/2/profile/{USER}/statuses?count=20&since={since}")
        if data:
            new = [p for p in data.get("results", []) if int(p["id"]) > last]
    except Exception as e:
        print(f"timeline fetch failed: {e}")
    if new:
        new.sort(key=lambda p: int(p["id"]))
        lines = []
        for p in new:
            media = p.get("media", {}) or {}
            items = media.get("all", []) if isinstance(media, dict) else []
            lines.append(f"- {p.get('created_at')} {p.get('text','')!r} "
                         f"https://x.com/{USER}/status/{p['id']} media={len(items)}")
            for m in items:
                lines.append(f"  - {m.get('type')} {m.get('url')}")
        open("new_posts.md", "w").write("\n".join(lines) + "\n")
        state["last_id"] = max(int(p["id"]) for p in new)
        author = new[-1].get("author", {}) or {}
        if author.get("statuses") is not None:
            state["statuses"] = author["statuses"]
        json.dump(state, open("state.json", "w"))
        print("\n".join(lines))
        return
    # Fallback: tweet-count check via the single-status endpoint,
    # which keeps working when the timeline endpoint fails.
    try:
        data = fetch(f"https://api.fxtwitter.com/2/status/{last}")
        count = data["status"]["author"]["statuses"]
    except Exception as e:
        print(f"count fetch failed: {e}")
        return
    known = state.get("statuses")
    if known is not None and count > known:
        msg = (f"tweet count increased: {known} -> {count}\n"
               f"profile: https://x.com/{USER}\n"
               f"last known post: https://x.com/{USER}/status/{last}\n")
        open("new_posts.md", "w").write(msg)
        state["statuses"] = count
        json.dump(state, open("state.json", "w"))
        print(msg)
    else:
        if known is None:
            state["statuses"] = count
            json.dump(state, open("state.json", "w"))
        print(f"no new posts (statuses={count})")

if __name__ == "__main__":
    main()
