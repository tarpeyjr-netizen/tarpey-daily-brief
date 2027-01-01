"""Pick this week's two books at random, without repeats until a list is used up.

Run from the repository root. Records picks in jobs/rosters/books-history.csv, so a
second run on the same date returns the same books.
"""
import csv, datetime, os, random
from zoneinfo import ZoneInfo

HISTORY = 'jobs/rosters/books-history.csv'
LISTS = {'week': 'jobs/rosters/books.csv', 'shelf': 'jobs/rosters/books-read.csv'}

today = datetime.datetime.now(ZoneInfo('America/New_York')).date().isoformat()
history = []
if os.path.exists(HISTORY):
    with open(HISTORY, newline='') as f:
        history = list(csv.DictReader(f))

for name, path in LISTS.items():
    with open(path, newline='') as f:
        books = list(csv.DictReader(f))
    if name == 'week':
        books = [b for b in books if b['title'] != 'The Great Gatsby']
    mine = [h for h in history if h['list'] == name]
    done = [h for h in mine if h['date'] == today]
    book = next((b for b in books if done and b['title'] == done[-1]['title']), None)
    if book is None:
        # Replay history to find what has been used in the current pass.
        used, titles = set(), {b['title'] for b in books}
        for h in mine:
            used.add(h['title'])
            if titles <= used:
                used = set()
        book = random.choice([b for b in books if b['title'] not in used])
        history.append({'date': today, 'list': name, 'title': book['title']})
    print(name, '|', ' | '.join(v or '' for k, v in book.items() if k != 'read'))

with open(HISTORY, 'w', newline='') as f:
    w = csv.DictWriter(f, ['date', 'list', 'title'], lineterminator='\n')
    w.writeheader()
    w.writerows(history)
