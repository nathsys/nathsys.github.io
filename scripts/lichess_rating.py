#!/usr/bin/env python3
"""Writes the bot's current blitz rating into the page.

Run by the Pages workflow before publishing, like github_stats.py. If the API
can't be reached, the rating committed last time is published instead. The
rating comes from the Sunsnake site, which asks Lichess for it every hour.

Usage: python3 scripts/lichess_rating.py public/index.html
"""
import json
import re
import sys
import urllib.request

URL = "https://nathsys.dev/sunsnake/ratings.json"
RATING = re.compile(r'(<span class="rating">)\d+( blitz</span>)')


def main(page):
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "site-stats"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            rating = int(json.load(resp)["engine"])
    except Exception as e:  # keep the committed rating rather than failing the deploy
        print(f"::warning::lichess_rating: keeping the previous rating ({e})")
        return
    text = open(page, encoding="utf-8").read()
    text, found = RATING.subn(rf"\g<1>{rating}\g<2>", text)
    if found != 1:
        sys.exit(f"lichess_rating: expected one rating in {page}, found {found}")
    open(page, "w", encoding="utf-8").write(text)
    print(f"lichess_rating: {rating}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "public/index.html")
