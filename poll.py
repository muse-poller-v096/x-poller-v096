import base64, json, urllib.request

USER = base64.b64decode("bWVydW1vcnVfY3Y=").decode()

def main():
    try:
        state = json.load(open("state.json"))
    except Exception:
        state = {"last_id": 2138122925303902390}
    last = state["last_id"]
    since = (last >> 22) // 1000 + 1288834974
    url = f"https://api.fxtwitter.com/2/profile/{USER}/statuses?count=20&since={since}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            if r.status == 204:
                print("no new posts"); return
            data = json.load(r)
    except Exception as e:
        print(f"fetch failed: {e}"); return
    new = [p for p in data.get("results", []) if int(p["id"]) > last]
    if not new:
        print("no new posts"); return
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
    json.dump(state, open("state.json", "w"))
    print("new posts found")

if __name__ == "__main__":
    main()
