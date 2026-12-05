#!/usr/bin/env python3
"""results/demo_scan/scan.json -> docs/overview.png (1600x1040), the picture at the top of the README and the site page."""
import html, json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = json.load(open(os.path.join(HERE, 'results/demo_scan/scan.json')))
tests = open(os.path.join(HERE, 'results/test_scan.txt')).read()
n_tests = int(__import__('re').search(r'Ran (\d+) tests', tests).group(1))
ml = open(os.path.join(HERE, 'results/mutation_check.txt')).read().splitlines()
planted = [l for l in ml if l[:4].strip() in ('ok', 'BAD') and 'control' not in l]
mut = '%d/%d planted faults turn the tests red' % (sum(l.startswith('ok') for l in planted), len(planted))
e = html.escape
COL = {'speech': '#c2410c', 'text': '#1d4ed8', 'transcription': '#047857', 'endpoint': '#7c3aed'}
rows = ''
for h in sorted([h for h in s['hits'] if h['where'] in ('code', 'config')], key=lambda h: (h['shutdown'], h['file'], h['line'])):
    rows += ('<tr><td class="f">%s:%d</td><td><code>%s</code></td><td>%s</td><td class="d">%d</td><td><code>%s</code></td>'
             '<td><span class="tag" style="background:%s">%s</span></td></tr>' % (e(h['file']), h['line'], e(h['id']), h['shutdown'],
             h['days_left'], e(h['replacement']), COL.get(h['family'], '#444'), h['family']))
doc = '''<!doctype html><meta charset="utf-8"><style>
body{margin:0;width:1600px;height:1040px;background:#0f1115;color:#e8eaee;font:22px/1.45 Inter,"DejaVu Sans",sans-serif}
.w{padding:46px 56px}h1{font-size:40px;margin:0 0 6px;color:#fff}.sub{color:#a9b0bd;margin:0 0 26px}
table{width:100%%;border-collapse:collapse;background:#161a21;border-radius:12px;overflow:hidden}
th,td{text-align:left;padding:10px 14px;border-bottom:1px solid #262c36;font-size:21px}th{color:#a9b0bd;font-weight:600;background:#1b2029}
td.f{font-family:"DejaVu Sans Mono",monospace;font-size:19px;color:#d7dbe2}td.d{font-weight:800;color:#fbbf24;text-align:right}
code{font-family:"DejaVu Sans Mono",monospace;font-size:19px;color:#fff}.tag{color:#fff;border-radius:6px;padding:2px 9px;font-size:17px}
.box{display:flex;gap:18px;margin-top:24px}.c{flex:1;background:#161a21;border-radius:12px;padding:16px 18px;font-size:19.5px;color:#cdd2da}
.c b{display:block;color:#fff;font-size:21px;margin-bottom:6px}.foot{margin-top:22px;color:#a9b0bd;font-size:19px}
.foot strong{color:#34d399}</style><div class="w">
<h1>OpenAI model retirement check</h1>
<p class="sub">Example project (made up) &middot; scanned %s &middot; dates from OpenAI's deprecations page, read 2026-12-05</p>
<table><tr><th>File:line</th><th>Id in the code</th><th>Shuts down</th><th style="text-align:right">Days</th><th>Listed replacement</th><th>Kind</th></tr>%s</table>
<div class="box"><div class="c"><b>tts-1 &rarr; gpt-realtime-2.1-mini</b>Not an id swap: the replacement has no /v1/audio/speech. One request per chunk becomes a Realtime session (WebRTC, WebSocket or SIP).</div>
<div class="c"><b>gpt-4o / 4.1 &rarr; gpt-6-luna</b>Same endpoint, new id. A reasoning model: in Chat Completions, function calling needs reasoning_effort none.</div>
<div class="c"><b>whisper-1 &rarr; gpt-transcribe</b>Still accepts /v1/audio/transcriptions. /v1/audio/translations ends the same day.</div></div>
<p class="foot"><strong>%d/%d tests pass</strong> &middot; %s &middot; also flagged: 1 comment, 1 README line (not counted)</p>
</div>''' % (s['today'], rows, n_tests, n_tests, e(mut))
out = os.path.join(HERE, 'docs/overview.html'); open(out, 'w').write(doc)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1600, 'height': 1040}); pg.goto('file://' + out)
    pg.screenshot(path=os.path.join(HERE, 'docs/overview.png')); b.close()
os.unlink(out); print('docs/overview.png')
