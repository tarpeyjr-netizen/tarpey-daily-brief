# weekly-training.html — Weekly Training

Cadence: every day (part of the Daily routine). History: NONE — the page is regenerated whole each
run by a script, no editions and no merge step. It sits beside training.html (the per-exercise
tracker, Mondays and Fridays); the two pages do not share code or data.

Shows, per Monday-start week: running miles and minutes, rowing kilometers and minutes, and the weekly
max for bench, squat, deadlift and overhead press (barbell, Swiss bar and dumbbell combined,
dumbbells counted as the pair). Tiles, charts, one-row-per-week table with an Average row, and a
new-high ring on the lift charts.

Everything is computed by `tools/weekly_training.py` from the inputs below. Do not hand-write the page,
do not research anything on the web, and do not estimate a missing number.

## Gate
None. Runs every day.

## 1 — Inputs (THIS PAGE NEEDS THE GOOGLE DRIVE CONNECTOR)

a. Running logs — TWO Google Sheets with the same layout:
   - "2026 Tracker", fileId `1ejIIxiPzVu6hvUDMDyAiGvCVS9Rm8DzpQjeADa7uvm4` -> `$WORKDIR/tracker.xlsx` (--xlsx)
   - "2027 Tracker", fileId `1CPmv0bfuHEfrnWjXsQoMU_B8foslAahlwdv0pcAX-1A` -> `$WORKDIR/tracker-2027.xlsx` (--xlsx-2027)
   For each one, call the Drive connector's download_file_content with
   exportMimeType `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`.
   The tool saves the .xlsx to a path it prints; if it returns base64 inline instead, decode it
   (`base64 -d`) into the path above. Do NOT use read_file_content for this sheet: it only
   returns a sample of rows.

b. Lifting logs — TWO Google Docs, each read with read_file_content:
   - 2026 log, fileId `1kOu681X9cQD3vYJNJhWiYSriB22qlzVxGyMYNoW8t54` -> --doc (finished year, still required)
   - 2027 log, fileId `15EXfFRJaXELLVyIu9UDav4OQ3pDDXBKhZWS0JP3Fam8` -> --doc-2027 (the same doc
     training.md reads). An empty 2027 log is normal until the first entry: save it and carry on.
   For each doc: The result is large and is saved to a file; use that
   file as-is, or for an inline 2027 result write `$WORKDIR/lifting-2027.txt` (the script accepts the raw JSON `{"fileContent": ...}` or plain text). If the result
   comes back inline, write it unchanged to `$WORKDIR/lifting-doc.txt`.

c. Rowing — Concept2 logbook API.
   The API token is the text of the private Google Doc "concept2-token.txt", fileId
   `1XcQGv3xYs8CYRDe1kOMaFuN1jovAHx905__j_ABxvkk` (owned by the Drive connector's account).
   Read it with read_file_content; `fileContent` is the bare token. Write it to
   `$WORKDIR/c2tok` (printf '%s', no newline) and never print it, log it, put it in a commit, or
   echo it in the report. Then:
     python3 tools/concept2_weekly.py --token-file "$WORKDIR/c2tok" --recent-days 30 --out "$WORKDIR/rowing.csv" --today "$TODAY"
   and delete `$WORKDIR/c2tok` afterwards. Use `$WORKDIR/rowing.csv` as the --rowing input.
   If the token read or the API call fails (network blocked, 401 = token expired), do NOT fail the
   page: fall back to `jobs/data/rowing-weekly.csv` from the clone. Its `# as_of:` date is then
   old, and once it is more than 3 days old the page shows a stale-rowing warning by itself.
   Report "rowing: fallback" in the page's report line so the owner knows to regenerate the token
   (Concept2 > Edit Profile > Applications > Concept2 Logbook API integration).

If a. or b. fails, or either sheet or the 2026 log comes back empty, this is a FAILED page — report the error. Do not publish a
page built from stale or invented data. The page keeps the last good version.

## 2 — Build
python3 -c "import openpyxl" 2>/dev/null || pip install -q --break-system-packages openpyxl

BUILD_ID=$(date -u +%Y-%m-%dT%H%M%SZ)
TODAY=$(TZ=America/New_York date +%F)
# ROWING_CSV=$WORKDIR/rowing.csv, or jobs/data/rowing-weekly.csv when falling back (see 1c)
python3 tools/weekly_training.py \
  --xlsx "$WORKDIR/tracker.xlsx" --xlsx-2027 "$WORKDIR/tracker-2027.xlsx" --doc "<path to the 2026 doc result file>" --doc-2027 "<path to the 2027 doc result file>" \
  --rowing "$ROWING_CSV" --template tools/weekly_training_template.html \
  --out "$WORKDIR/weekly-training.html" --build-id "$BUILD_ID" --today "$TODAY" \
  --history jobs/data/weekly-training-history.csv --recent-days 30

The script prints one line: `weeks=N runs_total=N rowing_as_of=DATE -> <file>`. Sanity checks
before committing — if either fails, record the page FAILED and do not commit:
  - weeks is at least 47 and runs_total is at least 150
  - the output's first line is `<!-- build: <BUILD_ID> -->`

The build stamp is the first line of the file; the shared publish block (STEP B 6 and STEP D) then
commits and verifies it like any other page.

## 2b — History (only the last 30 days is refreshed)
`jobs/data/weekly-training-history.csv` holds every finished week. Each run recomputes only weeks
starting on or after the Monday of (today − 30 days) and keeps older weeks exactly as saved, then
rewrites the file. The Sheet and Doc are still read whole (the connector cannot read a slice), but
the rowing API call fetches only the last 30 days. Commit the updated history file together with
weekly-training.html in the same page commit. If the history file is missing, the script rebuilds
every week from the sources (full rebuild). To force a full refresh of older weeks, delete the
history file and run once.

## 3 — Limits to know about
- The running log is the "Workout Log" tab of the 2026 Tracker; the script assumes its rows carry
  their own year and the lifting doc is newest-first with headings like `11/22` or `Sunday 11/22`.
  If a new year's tracker or doc layout appears, the page needs a human to repoint these inputs.
- The Sheet's Workout Log counts a run only when its distance cell is a number greater than zero.
- Lift numbers are parsed from free text. A heading the parser does not recognise is skipped, not
  guessed. `python3 tools/weekly_training.py ... --dump-weekly weekly.csv` writes the computed
  weekly table for checking.
