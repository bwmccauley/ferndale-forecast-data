#!/usr/bin/env python3
"""Checks data.json before it goes live. Exit code 1 means a problem was found.
Run locally:  python3 tools/check_data.py
Also runs on every push through .github/workflows/validate-data.yml"""
import json, sys, time

RANGE = {'t': (-60, 130), 'h': (0, 100), 'p': (25, 32), 'w': (0, 200), 'g': (0, 250), 'r': (0, 30)}
SKY = {'sunny', 'partly', 'cloudy', 'rain', 'snow'}
SOURCES_FIELDS = {'t','h','p','w','g','r','sky'}
CFG_NUM = ['frost', 'wind', 'gust', 'rain', 'lat', 'lon', 'elev']
problems, warnings = [], []

def bad(msg): problems.append(msg)
def warn(msg): warnings.append(msg)
def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float('inf')

try:
    data = json.load(open('data.json'))
except Exception as e:
    print('data.json is not valid JSON:', e); sys.exit(1)

if data.get('schema', 1) not in (1, 2): print('PROBLEM: unknown schema version', data.get('schema')); sys.exit(1)
cfg, readings = data.get('cfg'), data.get('readings')
if not isinstance(cfg, dict): bad('"cfg" is missing or not an object')
else:
    for k in CFG_NUM:
        if k in cfg and not num(cfg[k]): bad('cfg.%s must be a number' % k)
    if not (-90 <= cfg.get('lat', 0) <= 90 and -180 <= cfg.get('lon', 0) <= 180): bad('cfg lat/lon out of range')
    for k in ('lat', 'lon'):
        if k in cfg and num(cfg[k]) and len(repr(float(cfg[k])).split('.')[-1]) > 2:
            warn('cfg.%s has more than 2 decimals; that points to a spot smaller than a city block. Round it to keep the station location general.' % k)
if not isinstance(readings, list):
    bad('"readings" is missing or not a list'); readings = []

now = time.time() * 1000
seen = {}
for i, r in enumerate(readings):
    tag = 'reading #%d' % (i + 1)
    if not isinstance(r, dict): bad(tag + ' is not an object'); continue
    ts = r.get('ts')
    if not num(ts) or ts != int(ts): bad(tag + ': "ts" must be a whole number of milliseconds'); continue
    tag += ' (ts %d)' % ts
    if ts < 1577836800000 or ts > now + 10 * 60 * 1000: bad(tag + ': time is before 2020 or in the future')
    if ts in seen: bad(tag + ': same time as reading #%d' % seen[ts])
    seen[ts] = i + 1
    if not num(r.get('t')): bad(tag + ': temperature "t" is required and must be a number')
    for k, (lo, hi) in RANGE.items():
        if k in r:
            if not num(r[k]): bad('%s: "%s" must be a number' % (tag, k))
            elif not lo <= r[k] <= hi: bad('%s: "%s" = %s is outside %s to %s' % (tag, k, r[k], lo, hi))
    if 'sky' in r and r['sky'] not in SKY: bad('%s: "sky" must be one of %s' % (tag, sorted(SKY)))
    if 'corrected' in r:
        cv = r['corrected']
        if not num(cv): bad(tag + ': "corrected" must be a number (milliseconds since 1970)')
        elif num(ts) and cv < ts: bad(tag + ': "corrected" is earlier than the reading itself')
    if 'src' in r:
        if data.get('schema') == 2: bad(tag + ': "src" is the old format; use "sources" in schema 2')
        elif not (isinstance(r['src'], str) and r['src'].strip()): bad(tag + ': "src" must be non-empty text')
    if 'sources' in r:
        sr = r['sources']
        if not isinstance(sr, dict) or not sr: bad(tag + ': "sources" must be a non-empty object')
        else:
            for k, v in sr.items():
                if k not in SOURCES_FIELDS: bad('%s: "sources" names unknown field "%s"' % (tag, k))
                elif k not in r: bad('%s: "sources" lists "%s" but the reading has no such value' % (tag, k))
                if not (isinstance(v, str) and v.strip()) or v == 'console': bad('%s: source for "%s" must be non-empty text and not "console" (console is the default)' % (tag, k))
    if num(r.get('w')) and num(r.get('g')) and r['g'] < r['w']: warn(tag + ': gust is lower than wind')
    for k in r:
        if k not in ('ts', 't', 'h', 'p', 'w', 'g', 'r', 'sky', 'src', 'sources', 'corrected'): warn('%s: unknown field "%s"' % (tag, k))
ordered = [r['ts'] for r in readings if isinstance(r, dict) and num(r.get('ts'))]
if ordered != sorted(ordered): warn('readings are not in time order (the site sorts them, but keep the file tidy)')

for w in warnings: print('warning:', w)
for p in problems: print('PROBLEM:', p)
print('%d readings checked, %d problem(s), %d warning(s)' % (len(readings), len(problems), len(warnings)))
sys.exit(1 if problems else 0)
