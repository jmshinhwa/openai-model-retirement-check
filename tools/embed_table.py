#!/usr/bin/env python3
"""Rebuild the TABLE block inside oai_retire_check.py from a saved copy of the deprecations page markdown.
  python3 tools/embed_table.py docs/sources/deprecations_<date>.md <YYYY-MM-DD read date>"""
import json, os, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import oai_retire_check as m
src, read = sys.argv[1], sys.argv[2]
rows = m.parse_table(open(src, encoding='utf-8').read())
p = os.path.join(HERE, 'oai_retire_check.py')
s = open(p, encoding='utf-8').read()
body = 'TABLE = [\n' + ''.join('    %s,\n' % json.dumps(r, ensure_ascii=False) for r in rows) + ']\n'
s = re.sub(r'(# BEGIN TABLE\n).*?(# END TABLE)', lambda x: x.group(1) + body + x.group(2), s, flags=re.S)
s = re.sub(r"TABLE_READ = '[^']*'", "TABLE_READ = '%s'" % read, s)
tmp = p + '.tmp'; open(tmp, 'w', encoding='utf-8').write(s); os.replace(tmp, p)
print('rows', len(rows), 'ids', sum(len(r['ids']) for r in rows))
