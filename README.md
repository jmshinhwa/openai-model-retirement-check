# OpenAI model retirement check

OpenAI shuts down `tts-1`, `tts-1-hd` and `gpt-4o-mini-tts` on **January 6, 2027**, the GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini snapshots on **January 14, 2027**, and `whisper-1` with `/v1/audio/translations` on **February 26, 2027**.
After that date a request that names one of them stops working. Most codebases name the model in more places than anyone remembers: an `.env.example`, a YAML fallback, a browser extension, a fine-tuned id.

![Example report: 10 retiring ids in 6 files, with dates, days left and the listed replacement](docs/overview.png)

A real terminal run of the scan below (sped up): ![A real terminal run: the scan on the demo app](docs/demo.gif)

`oai_retire_check.py` is one Python file with no dependencies. It walks a repo and lists every retiring model id and endpoint with file and line, the shutdown date, the days left, the replacement OpenAI lists, and what actually changes in the code.

## One command

```bash
python3 oai_retire_check.py /path/to/your/repo
```

Real output on the example project in this repo (`example/podcast_app`, made up), run on 2026-12-05:

```text
file:line  id  [kind]   /   shutdown date -> the replacement OpenAI lists

.env.example:3  tts-1  [speech]
    shuts down 2027-01-06 (in 32 days) -> gpt-realtime-2.1-mini
app/tts.py:4  tts-1-hd  [speech]
    shuts down 2027-01-06 (in 32 days) -> gpt-realtime-2.1-mini
extension/background.js:6  tts-1  [speech]
    shuts down 2027-01-06 (in 32 days) -> gpt-realtime-2.1-mini
.env.example:2  gpt-4o (alias of gpt-4o-2024-08-06)  [text]
    shuts down 2027-01-14 (in 40 days) -> gpt-6-luna
...
web/transcribe.ts:13  /v1/audio/translations  [endpoint]
    shuts down 2027-02-26 (in 83 days) -> /v1/realtime/translations

12 retiring ids in 7 files (10 in code/config, 2 in comments/docs). 10 shut down within 90 days or already.
```

Full output: [results/demo_scan/scan.txt](results/demo_scan/scan.txt) · [scan.md](results/demo_scan/scan.md) · [scan.json](results/demo_scan/scan.json)

Options:

| Flag | What it does |
|---|---|
| `--fail-within DAYS` | Exit 1 if a hit in code or config shuts down within DAYS (default 90). Anything already shut down always fails. |
| `--live` | Read today's deprecations page instead of the copy built in. Falls back to the built-in copy with a warning if the page does not answer. |
| `--strict` | Count mentions in comments and docs toward the exit code too. |
| `--out DIR` | Also write `scan.json` and `scan.md`. |
| `--include-vendor` | Also scan `node_modules`, `vendor`, `site-packages` (a library's default model counts too). |

## The dates

From OpenAI's deprecations page, read 2026-12-05 (raw copies in [docs/sources](docs/sources/SOURCES.md)). Check the page again before you plan; OpenAI adds rows.

| Shuts down | Ids | Listed replacement | What changes in your code |
|---|---|---|---|
| 2027-01-06 | `tts-1`, `tts-1-hd`, `gpt-4o-mini-tts` (and its dated snapshots) | `gpt-realtime-2.1-mini` | A rewrite of each speech call. The replacement does not support `/v1/audio/speech`; it runs on `/v1/realtime` over WebRTC, WebSocket or SIP. "Post text, get an MP3 back" becomes "open a session, send text, receive audio as it streams". If you cached or served the file, you now build it yourself. |
| 2027-01-14 | `gpt-4o-2024-08-06`, `gpt-4o-2024-11-20`, `gpt-4o-mini-2024-07-18`, `gpt-4.1-2025-04-14`, `gpt-4.1-mini-2025-04-14` | `gpt-6-luna` | Same endpoint, new id. `gpt-6-luna` is a reasoning model (`reasoning.effort` defaults to medium); in Chat Completions, function calling works only with `reasoning_effort` set to `none`. Compare output, latency and cost on your own requests first. |
| 2027-02-26 | `whisper-1`, `gpt-4o-transcribe`, `gpt-4o-mini-transcribe`, `gpt-4o-transcribe-diarize` | `gpt-transcribe` or `gpt-live-transcribe` | `gpt-transcribe` still accepts `/v1/audio/transcriptions`, so a file upload is usually an id change. `gpt-live-transcribe` is for live audio only. |
| 2027-02-26 | `/v1/audio/translations` (endpoint) | `/v1/realtime/translations` | A Realtime session endpoint instead of a file upload. |

The bare aliases `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` are not rows in the table; each one's model page names a default snapshot that is (also saved in `docs/sources`), so the scanner reports them with that snapshot's date.

The built-in table holds all 150 rows of the page (185 ids, upcoming and past), so it also catches `gpt-5`, `o3` and `o3-pro` (December 11, 2026), the `gpt-realtime` and `gpt-audio` families (January 20, 2027), `gpt-image-2` (February 10, 2027), and ids that are already shut down.

## In CI

```yaml
# .github/workflows/openai-retirement.yml
on:
  pull_request:
  schedule:
    - cron: "0 7 * * 1"
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: jmshinhwa/openai-model-retirement-check@v1
        with:
          fail-within: "45"
```

The weekly run matters more than the pull-request run: new rows appear on OpenAI's page while your code stays the same.

## How it matches

- Whole tokens only. `gpt-4o-2026-03-01`, `gpt-5.2`, `tts-10` or `my-gpt-4o-wrapper` are not `gpt-4o` or `tts-1`.
- A fine-tuned id (`ft:gpt-4o-mini-2024-07-18:org::id`) is reported as its base model; OpenAI's page says fine-tuned models follow the base model's schedule.
- Ids that are also ordinary words or flags (`ada`, `davinci`, `o1`, `o3`) count only as a quoted string.
- A line that is a comment, and any `.md`/`.txt` file, is listed separately and does not fail the run unless you pass `--strict`.
- Call sites are listed next to the ids (`audio.speech.create`, `fetch(".../v1/audio/speech")`, `audio.transcriptions.create`), because the id often sits in config while the code that has to change sits somewhere else.

## What the scan cannot know

- Model names built at runtime, stored in a database, or set in a dashboard (Assistants, prompts saved on the platform).
- Azure OpenAI deployments and other providers that serve OpenAI models: they publish their own retirement dates. The scan finds the id; check that provider's schedule.
- Whether your prompts still give the same results on the replacement. Only running your own requests against both answers that.
- Copies of your app already installed (browser extensions, desktop apps) that never update keep calling the old model.

## Tests

```bash
python3 tests/test_scan.py       # 19 checks
python3 tests/mutation_check.py  # plants 11 faults in a copy of the scanner; each must turn the tests red
```

The tests check that the built-in table is exactly what the saved copy of OpenAI's page parses to, the dates and replacements quoted above, the alias pages, a hit, a comment-only mention, lookalike ids that must not match, short ids, fine-tuned ids, endpoints, the exit-code window, `.env.example`/YAML, and vendor folders.

Last run: **19/19 pass**, **11/11 planted faults caught** ([results](results/)).

To refresh the built-in table from a newer copy of the page: save it under `docs/sources/` and run `python3 tools/embed_table.py docs/sources/<file>.md <read date>`.

## Need it done?

I do this migration as fixed-price work: the scan on your repo, then the speech calls moved to the Realtime API, the chat models switched and checked against your own requests, and the change shipped before the date.

- Case page: [getreadystack.com/work/openai-model-retirement](https://getreadystack.com/work/openai-model-retirement/)
- Hire me on Upwork: [upwork.com/freelancers/~01bbdf6102dc8e52d4](https://www.upwork.com/freelancers/~01bbdf6102dc8e52d4)

Not affiliated with OpenAI. Dates and replacements are OpenAI's; the notes on what changes are mine, from the model pages listed in `docs/sources`.

## License

MIT

## Other dates that break things

Free checkers that run in your browser, on [jmshinhwa.org](https://jmshinhwa.org/): [ZeroSSL limits free ACME certificates in early 2027](https://jmshinhwa.org/tools/zerossl-acme-migration-calculator/) · [Pipedream workflows can be downloaded until April 30, 2027](https://jmshinhwa.org/tools/pipedream-alternative-migration-checker/) · [Zapier counts MCP calls as tasks from January 5, 2027](https://jmshinhwa.org/tools/zapier-mcp-cost-calculator/)
