#!/usr/bin/env python3
"""Recent releases for music.html, from Apple's public iTunes Search API — no web search needed.

Usage:  python3 jobs/tools/apple_music.py [DAYS]      (default 14, counted back from today)

Reads jobs/rosters/music.csv and, per artist, makes two calls:
  1. lookup by Apple artist ID, newest songs first   -> the artist's own releases
  2. song search on the artist's name                 -> also catches featured spots,
                                                         collaborations and soundtrack cuts
Compilations credited to "Various Artists" are dropped when they only repackage a song the
artist released before the window. A song counts when the roster artist is named in Apple's artist credit (whole-word match)
and its release date is within the last DAYS days or in the future (pre-release tracks of
an announced album). Tracks are grouped by release (single, EP, album).

Prints, per artist in roster order:

  ## <Artist>
  APPLE_RELEASE | <YYYY-MM-DD> | <credit> | <release name> | <kind> | <track, track, ...>
  APPLE_QUIET                                   (both calls worked, nothing in window)
  APPLE_FAILED | <error>                        (fall back to the web searches for this artist)
"""
import csv, datetime, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DAYS = int(sys.argv[1]) if len(sys.argv) > 1 else 14
TODAY = datetime.date.today()
START = TODAY - datetime.timedelta(days=DAYS)
UA = {"User-Agent": "Mozilla/5.0"}

def get(url):
    last = ""
    for wait in (0, 3, 10):                       # Apple rate-limits bursts (HTTP 403/429)
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r:
                return json.load(r).get("results", [])
        except Exception as e:
            last = str(e)
    raise RuntimeError(last)

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()

def credited(artist, credit):
    a, c = norm(artist), norm(credit)
    if a.startswith("the "):
        a = a[4:]
    return re.search(r"(^| )" + re.escape(a) + r"( |$)", c) is not None

def kind(n, name):
    if n == 1 or name.endswith("- Single"): return "single"
    if name.endswith("- EP"): return "EP"
    return "album"

def run(artist):
    q = urllib.parse.quote_plus(artist)
    songs = []
    ids = [r["artistId"] for r in get(f"https://itunes.apple.com/search?term={q}&entity=musicArtist&limit=5&country=us")
           if credited(artist, r.get("artistName", "")) and norm(r.get("artistName", "")).replace("the ", "", 1) == norm(artist).replace("the ", "", 1)]
    if ids:
        songs += get(f"https://itunes.apple.com/lookup?id={ids[0]}&entity=song&limit=50&sort=recent&country=us")
    songs += get(f"https://itunes.apple.com/search?term={q}&entity=song&limit=200&country=us")
    first = {}                                    # earliest date seen per song title
    for s in songs:
        if s.get("wrapperType") == "track" and s.get("releaseDate"):
            t = norm(re.sub(r"\(.*?\)|\[.*?\]", "", s.get("trackName", "")))
            first[t] = min(first.get(t, "9999"), s["releaseDate"][:10])
    rel = {}
    for s in songs:
        if s.get("wrapperType") != "track" or not credited(artist, s.get("artistName", "")):
            continue
        d = s.get("releaseDate", "")[:10]
        if not d or datetime.date.fromisoformat(d) < START:
            continue
        t = norm(re.sub(r"\(.*?\)|\[.*?\]", "", s.get("trackName", "")))
        if norm(s.get("collectionArtistName", "")) == "various artists" and first.get(t, d) < START.isoformat():
            continue                              # compilation repackaging an older song
        key = norm(s.get("collectionName", "")) or norm(s.get("trackName", ""))
        r = rel.setdefault(key, {"date": d, "credit": s.get("collectionArtistName") or s["artistName"],
                                 "name": s.get("collectionName", s.get("trackName", "")),
                                 "count": s.get("trackCount", 1), "tracks": []})
        r["date"] = min(r["date"], d)
        if s["trackName"] not in r["tracks"]:
            r["tracks"].append(s["trackName"])
    return sorted(rel.values(), key=lambda r: r["date"], reverse=True)

def main():
    with open(os.path.join(ROOT, "rosters", "music.csv"), newline="") as f:
        artists = [r["artist"].strip() for r in csv.DictReader(f) if r.get("artist", "").strip()]
    print(f"# Apple releases {START} to {TODAY} (plus future-dated tracks)")
    for a in artists:
        print(f"\n## {a}")
        try:
            rels = run(a)
        except Exception as e:
            print(f"APPLE_FAILED | {e}")
            continue
        if not rels:
            print("APPLE_QUIET")
        for r in rels:
            name = r["name"].replace("|", "/")
            print(f"APPLE_RELEASE | {r['date']} | {r['credit']} | {name} | {kind(r['count'], name)} | "
                  + ", ".join(t.replace("|", "/") for t in r["tracks"][:8]))
        time.sleep(1)

if __name__ == "__main__":
    main()
