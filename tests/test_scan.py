"""Tests for oai_retire_check.py. Standard library only:  python3 tests/test_scan.py
OAI_CHECK_PATH=<file> runs the same tests against another copy (tests/mutation_check.py uses it to prove they go red)."""
import contextlib, datetime as dt, importlib.util, io, os, re, shutil, sys, tempfile, unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, 'docs', 'sources')
spec = importlib.util.spec_from_file_location('oai', os.environ.get('OAI_CHECK_PATH') or os.path.join(HERE, 'oai_retire_check.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
TODAY = dt.date(2026, 12, 5)
IX = m.index(m.TABLE)


def ids(line):
    return [i for i, _ in m.find_ids(line, IX)]


def run(files, *args):
    d = tempfile.mkdtemp()
    try:
        for rel, body in files.items():
            p = os.path.join(d, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, 'w') as fh:
                fh.write(body)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = m.main([d, '--today', TODAY.isoformat(), '--json'] + list(args))
        import json
        return rc, json.loads(out.getvalue())
    finally:
        shutil.rmtree(d)


class Table(unittest.TestCase):
    def test_built_in_table_equals_saved_official_page(self):
        with open(os.path.join(SRC, 'deprecations_2026-12-05.md'), encoding='utf-8') as fh:
            self.assertEqual(m.parse_table(fh.read()), m.TABLE)

    def test_dates_and_replacements_the_readme_quotes(self):
        want = {'tts-1': ('2027-01-06', 'gpt-realtime-2.1-mini'), 'tts-1-hd': ('2027-01-06', 'gpt-realtime-2.1-mini'),
                'gpt-4o-mini-tts': ('2027-01-06', 'gpt-realtime-2.1-mini'),
                'gpt-4o-2024-08-06': ('2027-01-14', 'gpt-6-luna'), 'gpt-4o-2024-11-20': ('2027-01-14', 'gpt-6-luna'),
                'gpt-4o-mini-2024-07-18': ('2027-01-14', 'gpt-6-luna'), 'gpt-4.1-2025-04-14': ('2027-01-14', 'gpt-6-luna'),
                'gpt-4.1-mini-2025-04-14': ('2027-01-14', 'gpt-6-luna'),
                'whisper-1': ('2027-02-26', 'gpt-live-transcribe or gpt-transcribe'),
                '/v1/audio/translations': ('2027-02-26', '/v1/realtime/translations')}
        for k, v in want.items():
            self.assertEqual((IX[k]['shutdown'], IX[k]['replacement']), v, k)

    def test_id_listed_twice_keeps_the_earliest_date(self):
        rows = [{'ids': ['x-1'], 'shutdown': '2027-02-01', 'replacement': 'a', 'section': 'upcoming'},
                {'ids': ['x-1'], 'shutdown': '2027-01-01', 'replacement': 'b', 'section': 'upcoming'}]
        self.assertEqual(m.index(rows)['x-1']['shutdown'], '2027-01-01')
        self.assertEqual(m.index(list(reversed(rows)))['x-1']['shutdown'], '2027-01-01')

    def test_aliases_follow_the_default_snapshot_on_each_model_page(self):
        for alias, snap in m.ALIASES.items():
            with open(os.path.join(SRC, 'model_%s_2026-12-05.md' % alias), encoding='utf-8') as fh:
                self.assertIn('Default snapshot: `%s`' % snap, fh.read(), alias)
            self.assertEqual(IX[alias]['shutdown'], IX[snap]['shutdown'])
            self.assertEqual(IX[alias]['alias_of'], snap)

    def test_speech_note_matches_the_replacement_model_page(self):
        with open(os.path.join(SRC, 'model_gpt-realtime-2.1-mini_2026-12-05.md'), encoding='utf-8') as fh:
            page = fh.read()
        self.assertRegex(page, r'Speech generation \| `v1/audio/speech` \| Not supported')
        self.assertRegex(page, r'Realtime \| `v1/realtime` \| Supported')
        self.assertIn('does not support /v1/audio/speech', m.NOTES['speech'])


class Matching(unittest.TestCase):
    def test_hit_in_code(self):
        self.assertEqual(ids('client.audio.speech.create(model="tts-1", voice="alloy")'), ['tts-1'])
        self.assertEqual(ids("model: 'gpt-4o-mini',"), ['gpt-4o-mini'])
        self.assertEqual(ids('OPENAI_MODEL=gpt-4o'), ['gpt-4o'])

    def test_lookalikes_do_not_match(self):
        for line in ['model="gpt-4o-2026-03-01"', 'model="gpt-5.2"', 'model="tts-10"', 'model="gpt-4o-mini-tts-2026-06-01"',
                     'model="gpt-6-luna"', 'model="text-embedding-3-small"', 'my-gpt-4o-wrapper', 'gpt-4o_helper = 1',
                     'MY_gpt-4o = 1', 'Xgpt-4o']:
            self.assertEqual(ids(line), [], line)

    def test_distinct_ids_on_one_line(self):
        self.assertEqual(ids('fallback = ["gpt-4o", "gpt-4o-mini", "gpt-4.1."]'), ['gpt-4o', 'gpt-4o-mini', 'gpt-4.1'])

    def test_short_ids_only_as_quoted_strings(self):
        for line in ['ada = 3', 'CFLAGS = -O3', 'curie temperature', 'o3 = compute()', 'for o1 in rows:']:
            self.assertEqual(ids(line), [], line)
        self.assertEqual(ids('model="davinci"'), ['davinci'])
        self.assertEqual(ids("model='o3'"), ['o3'])

    def test_fine_tuned_id_maps_to_base(self):
        self.assertEqual(ids('model: ft:gpt-4o-mini-2024-07-18:acme::9xYz1234'), ['gpt-4o-mini-2024-07-18'])

    def test_endpoint(self):
        self.assertEqual(ids('fetch("https://api.openai.com/v1/audio/translations", opts)'), ['/v1/audio/translations'])
        self.assertEqual(ids('fetch("https://api.openai.com/v1/audio/transcriptions", opts)'), [])


class Report(unittest.TestCase):
    def test_comment_only_mention_is_listed_but_does_not_fail(self):
        rc, s = run({'app.py': '# we moved off gpt-4o-mini last year\nx = 1\n'})
        self.assertEqual(rc, 0)
        self.assertEqual([(h['id'], h['where']) for h in s['hits']], [('gpt-4o-mini', 'comment')])
        rc, s = run({'app.py': '# we moved off gpt-4o-mini last year\n'}, '--strict')
        self.assertEqual(rc, 1)

    def test_docs_mention_does_not_fail(self):
        rc, s = run({'README.md': 'We use gpt-4o today.\n'})
        self.assertEqual((rc, s['hits'][0]['where']), (0, 'docs'))

    def test_exit_code_follows_the_window(self):
        files = {'tts.py': 'MODEL = "tts-1"\n'}                     # 2027-01-06 = 32 days after 2026-12-05
        self.assertEqual(run(files, '--fail-within', '31')[0], 0)
        self.assertEqual(run(files, '--fail-within', '32')[0], 1)
        rc, s = run(files)
        self.assertEqual((rc, s['hits'][0]['days_left'], s['hits'][0]['family']), (1, 32, 'speech'))

    def test_already_shut_down_always_fails(self):
        rc, s = run({'a.py': 'MODEL = "gpt-4.1-nano"\n'}, '--fail-within', '0')
        self.assertEqual(rc, 1)
        self.assertLess(s['hits'][0]['days_left'], 0)

    def test_env_example_and_yaml_are_config(self):
        rc, s = run({'.env.example': 'OPENAI_TTS_MODEL=tts-1-hd\n', 'conf/models.yaml': 'primary: gpt-4.1\n'})
        self.assertEqual(sorted((h['file'], h['where']) for h in s['hits']),
                         [('.env.example', 'config'), (os.path.join('conf', 'models.yaml'), 'config')])

    def test_vendor_folders_skipped_unless_asked(self):
        files = {'node_modules/lib/index.js': 'const m = "gpt-4o";\n'}
        self.assertEqual(run(files)[1]['hits'], [])
        self.assertEqual(len(run(files, '--include-vendor')[1]['hits']), 1)

    def test_speech_call_site_and_note(self):
        rc, s = run({'tts.py': 'M = "tts-1"\nclient.audio.speech.create(model=M, voice="alloy", input=t)\n'})
        self.assertEqual([(c['line'], c['family']) for c in s['call_sites']], [(2, 'speech')])
        self.assertIn('speech', s['families'])

    def test_clean_repo_passes(self):
        rc, s = run({'a.py': 'MODEL = "gpt-6-luna"\n'})
        self.assertEqual((rc, s['hits']), (0, []))


if __name__ == '__main__':
    r = unittest.main(exit=False, verbosity=1).result
    sys.exit(0 if r.wasSuccessful() else 1)
