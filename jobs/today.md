# today — Today (daily morning page)

Published to https://tarpey-daily-brief.pages.dev/today.html. Personal morning page: informal,
brief, scannable. One edition only; each run replaces the page (no history).
Roster: jobs/rosters/today-teams.csv (team, espn_path, espn_id, season, fallback_source).
Timezone for every date and time: America/New_York.

## 1 — Gate
None. Build every day.

Drive: used only by step 3b. Every other step is web or feed based.

## 2 — Build the data sections with the tool
The tool fetches weather (Open-Meteo), the three index closes (Yahoo Finance), every
roster team's schedule (ESPN site API), the No. 1 film of the latest US weekend (Box Office
Mojo), and the No. 1 on five Billboard charts (Hot 100, Billboard 200, Americana/Folk Albums,
Bluegrass Albums, Hot Rock Songs), and the No. 1 show on Apple Podcasts (US, official
Apple feed), then writes the complete page. It applies the rules
below itself. Do not re-derive or "correct" its figures.

    BUILD_ID="$BUILD_ID" node jobs/tools/today.mjs "$WORKDIR/today.html" > "$WORKDIR/today.json"
    cat "$WORKDIR/today.json"

Rules the tool already applies, for reference:
- Markets use the most recent COMPLETED trading day (Friday on a Monday) and label that date.
  The note line flags correction territory, 3+ session streaks, and 5-session moves of 2% or more.
- All game times are converted from UTC to ET.
- A team outside its roster season window, or with no game within 3 weeks either side of
  today, is listed in the muted "Off-season" footnote and gets no rows.
- An in-season game with no final score in the feed shows "No result found". Never a guessed score.
- Entertainment: a box-office figure still marked estimated by Box Office Mojo shows "(est.)".
  A chart or box-office fetch that fails shows "Unavailable" and is listed under Gaps.
- W/L is shown as a letter chip and by colour, gains and losses by sign, arrow, and colour.

If the tool exits non-zero, record the page as FAILED with its stderr. Do not hand-build the
data sections.

## 2b — This week's tiny fix (built by the tool)
Source: jobs/rosters/today-fixes.csv (week_start, fix, note), 52 Mondays from 2027-01-04.
The tool puts that week's row at the top of the page every day, Monday to Sunday. Outside
those weeks there is no section. Nothing for the routine to fill in.

## 2c — Side quest (built by the tool)
Source: jobs/rosters/today-quests.csv (week_start, quest), 52 Mondays from 2027-01-04, already
picked and worded in the singular. Shown under the tiny fix, same quest Monday to Sunday.
Nothing for the routine to fill in.

## 3 — Headlines
Replace the line `<!-- HEADLINES -->` with three top stories from the Associated Press,
published in the last 24 hours. Pick major national or world stories. Skip sports and celebrity items.

apnews.com and reuters.com both refuse Claude's WebFetch and WebSearch (domain blocked, a
permanent error). Do not retry them and do not try to get around the block. Use AP wire stories
republished by PBS NewsHour instead: WebFetch `https://www.pbs.org/newshour/`, keep items whose
byline includes "Associated Press", and fetch each story page you use. Link the PBS URL and
credit it "AP via PBS NewsHour". If PBS fails, WebSearch for AP-bylined stories on other
outlets that carry the wire (ABC News, US News, Yahoo News).

    <section>
    <h2>Headlines</h2>
    <ul class="heads">
    <li><strong>[One-line headline in your own words]</strong><br>[One sentence of detail.] <span class="muted">(<a href="[story URL]">AP via PBS NewsHour</a>, [Mon D])</span></li>
    </ul>
    </section>

Write headlines in your own words, never copied. Use only facts stated in the story. If
fewer than three can be confirmed, show the ones you have and add the shortfall to the Gaps line.

## 3b — Nudger (temporary — remove when Jim says)
One contact a day from Jim's LinkedIn connections sheet, to prompt him to reach out.
Replace the line `<!-- NUDGE -->` with the section below.

Source: Drive file `14Of_KcueU2sdnId-GMHkVk2eW2Ns9wOTwoIDUFtE8XA` ("LinkedIn Connections (updated
2026-11-29 v2)", a Google Sheet, ~1,300 rows). This is the one sanctioned Drive read on this page.
Do NOT copy the list, or any part of it, into the repository.

1. Call the Drive `download_file_content` tool with that file ID and `exportMimeType`
   `text/csv`. Do NOT use `read_file_content` for this sheet: it returns only a sample of the
   rows. The tool saves the CSV to a file and returns its path. Read it with python's csv
   module (utf-8). Row 1 is the header: First Name, Last Name, URL, Email Address, Primary
   Company, Secondary Company, Company, Position, Connected On. Every row has 9 fields. Skip
   rows with no first and last name.
2. Drop rows whose Primary Company is `Family` (any case). Pick row `int(sha256(TODAY ISO date)) mod N`
   from what is left, so a same-day re-run picks the same person.
3. Public check: WebSearch the person's full name plus their sheet company/position (two or
   three searches at most). linkedin.com profile pages cannot be fetched from a routine
   (login wall), so do not try. Report only what a result clearly shows is the SAME person
   (matching name AND company, role or location). If identity is uncertain, say so; never
   guess. Never invent a job change.
4. Shared contacts and live profile data need Jim's LinkedIn login, which a routine does not
   have. Do not report shared contacts. The LinkedIn link in the section lets Jim open the
   profile himself.

    <section>
    <h2>Nudger</h2>
    <p><strong>[First Last]</strong> &middot; connected [connected_on]</p>
    <p>Primary company: [Primary Company, or "none"] &middot; Secondary company: [Secondary Company, or "none"]</p>
    <p>On your list: [position] at [company].</p>
    <p>Public check: [one or two sentences with what was confirmed, e.g. a new role, retirement,
    or move, with the source linked; or "No public update found."]</p>
    <p class="muted"><a href="[url from sheet]">LinkedIn profile</a> (open while signed in to see shared contacts)</p>
    </section>

Some newer rows have no URL: then omit the LinkedIn line.
Never put the person's email address on the page. If the Drive read or parse fails, replace
the placeholder with `<section><h2>Nudger</h2><p class="muted">Unavailable today.</p></section>`
and add the error to the Gaps line. A failed Nudger does not fail the page.

## 4 — Teams the feed could not cover
For each entry in today.json `manual` (in-season teams with no ESPN feed, or a failed
fetch), check its fallback_source site for a game yesterday or today. Replace
the line `<!-- MANUAL_TEAMS -->` with:

    <p class="muted" style="margin-top:10px"><strong>[Team]:</strong> [Yesterday: W/L score vs./at Opp] &middot; [Today: vs./at Opp, time ET or final]</p>

Leave out any part with no game; if neither day has a game, leave the team out. This page covers yesterday and today only: no next-game lines. If the site shows a game but no final score, write
"No result found". If `manual` is empty, delete the placeholder line.

## 5 — Email (not on this page)
This site is public (noindex only, no login). Do NOT put any email content on today.html.
The Nudger (step 3b) shows the sheet's name, tag, employer and role only. No email addresses.

## 6 — Finish
- Update the Gaps line in the Sources section if steps 3 or 4 added a gap.
- Confirm no `<!-- HEADLINES -->`, `<!-- MANUAL_TEAMS -->` or `<!-- NUDGE -->` placeholder remains.
- Confirm line 1 is `<!-- build: $BUILD_ID -->` (the tool writes it from the env var).
- No merge: this page keeps no prior editions. Commit per _publish.md B6.
