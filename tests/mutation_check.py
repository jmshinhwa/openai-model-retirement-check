"""Plants one fault at a time in a copy of oai_retire_check.py and runs tests/test_scan.py against it.
Every planted fault must turn the tests red; the unmodified copy must stay green.   python3 tests/mutation_check.py"""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = open(os.path.join(HERE, 'oai_retire_check.py'), encoding='utf-8').read()
MUTANTS = [
    ('none (control: must pass)', None, None),
    ('drop the tts-1-hd row from the built-in table', r'    \{"ids": \["tts-1-hd"\][^\n]*\n', ''),
    ('forget the gpt-4o alias', "    'gpt-4o': 'gpt-4o-2024-08-06',\n", ''),
    ('short ids match as plain words', "return '-' not in mid and '.' not in mid", 'return False'),
    ('comment lines count as code', r"COMMENT = re.compile(r'^\s*(#|//|--|/\*|\*|<!--|;|%|REM\b)')", "COMMENT = re.compile(r'(?!x)x')"),
    ('match inside longer tokens', "(?<![A-Za-z0-9._-])", ''),
    ('keep the latest date when an id is listed twice', "r['shutdown'] < by_id[i]['shutdown']", "r['shutdown'] > by_id[i]['shutdown']"),
    ('tts ids lose the speech family', "if m.startswith('tts-') or '-tts' in m:", "if False:"),
    ('fail window off by one', "h['days_left'] <= fail_within", "h['days_left'] < fail_within"),
    ('scan node_modules by default', "SKIP_DIRS = {'.git', 'node_modules',", "SKIP_DIRS = {'.git',"),
    ('trailing dot kept on ids', "mid = m.group(1).rstrip('.-_')", "mid = m.group(1)"),
    ('endpoints not matched', "        if ep in by_id:", "        if False:"),
]
bad = 0
for name, old, new in MUTANTS:
    s = SRC
    if old is not None:
        s2 = re.sub(old, new, s, count=1) if old.startswith('    \\{') else s.replace(old, new, 1)
        if s2 == s:
            print('NOT PLANTED (pattern missing): %s' % name); bad += 1; continue
        s = s2
    with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False) as fh:
        fh.write(s); path = fh.name
    r = subprocess.run([sys.executable, os.path.join(HERE, 'tests', 'test_scan.py')], env=dict(os.environ, OAI_CHECK_PATH=path),
                       capture_output=True, text=True)
    os.unlink(path)
    red = r.returncode != 0
    fails = re.search(r'FAILED \(([^)]*)\)', r.stderr)
    ok = (not red) if old is None else red
    bad += not ok
    print('%-4s %-50s %s' % ('ok' if ok else 'BAD', name, ('red: ' + fails.group(1)) if red else 'green'))
print('%d of %d behaved as expected' % (len(MUTANTS) - bad, len(MUTANTS)))
sys.exit(1 if bad else 0)
