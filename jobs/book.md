# book.html — Book of the Week

Cadence: Thursdays. History: NONE — two books, page replaced wholesale each run, no
<article class="edition"> blocks and no merge step.
Rosters: jobs/rosters/books.csv (title,author,year,country,read) — this week's pick
         jobs/rosters/books-read.csv (title,author) — "From Your Shelf", books Jim has read

## Gate
None. Runs every Thursday.

## 1 — Pick this week's books
Books are picked AT RANDOM, never in list order. Run once, from the clone root:

python3 jobs/tools/pick_book.py

The "week" line is this week's book (title | author | year | country). The "shelf" line is the
From Your Shelf book (title | author). Use exactly those two; do not swap or re-roll them.

The script records picks in jobs/rosters/books-history.csv so nothing repeats until its list is
used up. Commit that file together with the page:

git add -- book.html jobs/rosters/books-history.csv

The CSV has columns, so there is no entry string to parse. An earlier version of this job
parsed a single text column on the " – " separator, which silently skipped every book written
as "Title by Author (Year)" — roughly fifty of them, including Dune, Neuromancer, The Martian
and Fahrenheit 451. They are all in the rotation now. Do not reintroduce string parsing.

The `read` column records whether Jim has already read the book. It is NOT used for selection
today — a book he has read can still come up. Ignore it unless this spec says otherwise.

Three rows have no year (1916, Shantaram, Victory City). Look the year up during research
rather than leaving it blank.

## 2 — Research
Search the web for each of the following. Be accurate — do not invent details.

1. **Cover image URL** — a clean, high-quality cover. Good sources: Open Library
   (https://covers.openlibrary.org/b/isbn/{ISBN}-L.jpg), Wikimedia Commons, publisher sites.
   Must be a direct URL ending in .jpg, .png or .webp that loads publicly.
2. **Genre / literary style** — specific, not generic: "Southern Gothic", "Magical Realism",
   "Postmodern Novel", "Stream of Consciousness".
3. **Page count** — standard edition, approximate is fine.
4. **Plot synopsis** — 3–4 sentences. Vivid and engaging, not Wikipedia-flat. The world of the
   book, the central tension, the emotional core.
5. **Why Jim should read it** — 3–4 sentences written directly to him. Specific about what
   makes it worth his time: style, themes, what kind of reader it is for. A personal
   recommendation, not a blurb.

## 2b — Second book: From Your Shelf
A book Jim has already read: the "shelf" line from section 1.

The list was typed by hand: titles may be misspelled or shortened and authors may be blank or
partial. Identify the real book and show its correct full title and author. Do not edit the
CSV. If more than one book plausibly matches, pick the likeliest and say so in one line under
the title.

Research (search the web; do not invent details):
- Cover image, year, page count, genre — same standards as section 2.
- Decide: fiction or nonfiction.
- Synopsis — 3–4 sentences. No "Why You Should Read It"; he has read it.

FICTION: synopsis only.

NONFICTION: synopsis, then exactly 5 key ideas. For each idea:
- the idea, in 1–2 sentences, as the author argued it;
- a verdict: Holds up / Disputed / Outdated;
- 1–3 sentences on why, weighing evidence and criticism published since the book came out,
  with at least one source link you actually fetched or saw in search results.
Judge each idea separately. If you find no good evidence either way, write "Not verified"
rather than guessing. For contested political ideas, say who disputes it and why, without
taking a side.

## 2c — Host the covers on the site
Hotlinked covers fail to load for Jim. For each book, download the cover into the clone and
point the <img> at the local copy:

mkdir -p covers && curl -sSfL --max-time 60 -o covers/{ISBN}.jpg "{COVER_IMAGE_URL}" && file covers/{ISBN}.jpg

Use the src "/covers/{ISBN}.jpg" only if `file` reports an image. Check that it is the front
cover of the right book, not a title page, another language or a sequel. If there is no good
cover, leave the cover block out. If the download itself is blocked, use the remote URL and
say so in the page's STEP E line. Commit the downloaded files with the page:

git add -- covers/<each downloaded file>

## 3 — Page shell
Build stamp first line, above the doctype. Long date via `date +"%A, %B %-d, %Y"`.
Substitute every {PLACEHOLDER}. No edition history — write the page complete each run.

<!-- build: BUILD_ID -->
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="robots" content="noindex, nofollow">
  <title>Book of the Week — The Daily Brief</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body { background: #0f0f0f; color: #f0ede8; font-family: 'Georgia', 'Times New Roman', serif; min-height: 100vh; display: flex; flex-direction: column; align-items: center; }
    header { width: 100%; padding: 28px 32px 20px; text-align: center; border-bottom: 1px solid #222; }
    .header-label { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 11px; letter-spacing: 3px; text-transform: uppercase; color: #777; margin-bottom: 6px; }
    header h1 { font-size: clamp(22px, 4vw, 34px); font-weight: normal; letter-spacing: 0.02em; }
    .header-date { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 12px; color: #555; margin-top: 8px; letter-spacing: 1px; }
    .back { display: inline-block; font-size: 13px; color: #555; text-decoration: none; margin-top: 10px; }
    .back:hover { color: #999; }
    main { max-width: 760px; width: 100%; padding: 52px 24px 64px; }
    .cover-frame { text-align: center; margin-bottom: 44px; }
    .cover-frame img { max-width: 340px; width: 100%; max-height: 520px; object-fit: contain; border: 1px solid #2a2a2a; box-shadow: 0 0 0 8px #141414, 0 0 0 9px #272727, 0 32px 90px rgba(0,0,0,0.8); display: block; margin: 0 auto; }
    .meta h2 { font-size: clamp(22px, 3.5vw, 30px); font-weight: normal; line-height: 1.25; margin-bottom: 16px; }
    .meta-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 18px 28px; border-top: 1px solid #1e1e1e; padding-top: 20px; margin-bottom: 32px; }
    .meta-item { display: flex; flex-direction: column; gap: 5px; }
    .meta-label { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 10px; letter-spacing: 2px; text-transform: uppercase; color: #5a5a5a; }
    .meta-value { font-size: 15px; color: #ccc9c2; line-height: 1.4; }
    .section-block { background: #141414; border-left: 2px solid #3a3a3a; border-radius: 2px; padding: 20px 24px; margin-bottom: 18px; }
    .section-label { font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 10px; letter-spacing: 2px; text-transform: uppercase; color: #555; margin-bottom: 10px; }
    .section-block p { font-size: 16px; line-height: 1.78; color: #b0aca6; }
    footer { margin-top: auto; padding: 28px; font-family: 'Helvetica Neue', Arial, sans-serif; font-size: 11px; color: #333; letter-spacing: 1px; text-align: center; }
  </style>
</head>
<body>
<header>
  <div class="header-label">Tarpey Daily Brief</div>
  <h1>Book of the Week</h1>
  <div class="header-date">{THURSDAY_DATE_LONG}</div>
  <a class='back' href='/'>&larr; Back to dashboard</a>
</header>
<main>
  <div class="cover-frame">
    <img src="{COVER_IMAGE_URL}" alt="{TITLE}" onerror="this.style.opacity=0.3">
  </div>
  <div class="meta">
    <h2>{TITLE}</h2>
    <div class="meta-grid">
      <div class="meta-item"><span class="meta-label">Author</span><span class="meta-value">{AUTHOR}</span></div>
      <div class="meta-item"><span class="meta-label">Style</span><span class="meta-value">{LITERARY_STYLE}</span></div>
      <div class="meta-item"><span class="meta-label">Year</span><span class="meta-value">{YEAR}</span></div>
      <div class="meta-item"><span class="meta-label">Pages</span><span class="meta-value">{PAGE_COUNT}</span></div>
    </div>
    <div class="section-block">
      <div class="section-label">Plot Synopsis</div>
      <p>{PLOT_SYNOPSIS}</p>
    </div>
    <div class="section-block">
      <div class="section-label">Why You Should Read It</div>
      <p>{WHY_READ_IT}</p>
    </div>
  </div>
  {FROM_YOUR_SHELF}
</main>
<footer>Updated Thursdays &middot; Tarpey Daily Brief</footer>
<script>document.querySelectorAll('main a[href]').forEach(a=>{a.target='_blank';a.rel='noopener noreferrer';});</script>
</body>
</html>

{FROM_YOUR_SHELF}: a second block after the first, headed "From Your Shelf", using the same
cover-frame, meta, meta-grid and section-block markup (Author, Style, Year, Pages), with a
"Synopsis" section. Nonfiction adds a "5 Key Ideas" section: a numbered list, each item with
its verdict as a short tag, the reason and the source link.

If the second book fails, publish the first book anyway and say "From Your Shelf" could not be
built this week. Report that in the page's STEP E line.

{THURSDAY_DATE_LONG} format: "Thursday, June 5, 2026"
