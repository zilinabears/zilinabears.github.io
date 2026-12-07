#!/usr/bin/env python3
"""
Nechá na webe len posledných KEEP_POSTS príspevkov z Facebooku a Instagramu (predvolene 100)
a zmaže JSON aj fotky starších. Články z archívu (source "archiv") sa nepočítajú ani nemažú.
Zmaže aj fotky v assets/posts, na ktoré už žiadny príspevok neodkazuje.

Limit sa mení premennou repa KEEP_POSTS (Settings → Secrets and variables → Actions → Variables).
Použitie:  python scripts/prune_posts.py
"""
import glob
import os

from common import INDEX, POSTS_DIR, ROOT, load_json, save_json

SOCIAL = ("facebook", "instagram")


def prune(keep=None):
    keep = int(keep or os.environ.get("KEEP_POSTS") or 100)
    index = load_json(INDEX, [])
    social = sorted((p for p in index if p.get("source") in SOCIAL), key=lambda p: p["date"], reverse=True)
    drop = {p["id"] for p in social[keep:]}
    for pid in drop:
        try:
            os.remove(os.path.join(POSTS_DIR, f"{pid}.json"))
        except FileNotFoundError:
            pass
    index = [p for p in index if p["id"] not in drop]
    if drop:
        save_json(INDEX, index, indent=1)

    # fotky, na ktoré neodkazuje žiadny ponechaný príspevok
    used = set()
    for p in index:
        if p.get("source") not in SOCIAL:
            continue
        post = load_json(os.path.join(POSTS_DIR, f"{p['id']}.json"), {})
        used.update(post.get("images", []))
        if p.get("thumb"):
            used.add(p["thumb"])
    zmazane = 0
    for f in glob.glob(os.path.join(ROOT, "assets", "posts", "*")):
        rel = os.path.relpath(f, ROOT).replace(os.sep, "/")
        if rel not in used:
            os.remove(f)
            zmazane += 1
    print(f"Príspevky: ponechaných {min(len(social), keep)} z FB/IG (limit {keep}), "
          f"zmazaných {len(drop)} príspevkov a {zmazane} fotiek.")


if __name__ == "__main__":
    prune()
