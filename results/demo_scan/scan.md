# OpenAI model retirement check

Scanned 2026-12-05. Dates from https://developers.openai.com/api/docs/deprecations.md (read 2026-12-05; use --live for today's copy).

| File:line | Id | Shuts down | Days left | Replacement | Family | Where |
|---|---|---|---|---|---|---|
| `app/summarize.py:5` | `gpt-4-turbo` | 2026-10-23 | -43 | gpt-5.6-sol | text | comment |
| `.env.example:3` | `tts-1` | 2027-01-06 | 32 | gpt-realtime-2.1-mini | speech | config |
| `app/tts.py:4` | `tts-1-hd` | 2027-01-06 | 32 | gpt-realtime-2.1-mini | speech | code |
| `extension/background.js:6` | `tts-1` | 2027-01-06 | 32 | gpt-realtime-2.1-mini | speech | code |
| `.env.example:2` | `gpt-4o` (alias of `gpt-4o-2024-08-06`) | 2027-01-14 | 40 | gpt-6-luna | text | config |
| `README.md:2` | `gpt-4o` (alias of `gpt-4o-2024-08-06`) | 2027-01-14 | 40 | gpt-6-luna | text | docs |
| `app/summarize.py:6` | `gpt-4o-mini` (alias of `gpt-4o-mini-2024-07-18`) | 2027-01-14 | 40 | gpt-6-luna | text | code |
| `config/models.yaml:2` | `gpt-4.1` (alias of `gpt-4.1-2025-04-14`) | 2027-01-14 | 40 | gpt-6-luna | text | config |
| `config/models.yaml:3` | `gpt-4.1-mini` (alias of `gpt-4.1-mini-2025-04-14`) | 2027-01-14 | 40 | gpt-6-luna | text | config |
| `config/models.yaml:6` | `gpt-4o-mini-2024-07-18` | 2027-01-14 | 40 | gpt-6-luna | text | config |
| `web/transcribe.ts:7` | `whisper-1` | 2027-02-26 | 83 | gpt-live-transcribe or gpt-transcribe | transcription | code |
| `web/transcribe.ts:13` | `/v1/audio/translations` | 2027-02-26 | 83 | /v1/realtime/translations | endpoint | code |

## Call sites

- `app/tts.py:9` [speech] `with client.audio.speech.with_streaming_response.create(model=VOICE_MODEL, voice="alloy", input=text`
- `extension/background.js:3` [speech] `const res = await fetch("https://api.openai.com/v1/audio/speech", {`
- `web/transcribe.ts:7` [transcription] `const r = await openai.audio.transcriptions.create({ model: "whisper-1", file: fs.createReadStream(f`

## What changes

- **speech**: Speech (text-to-speech). The listed replacement, gpt-realtime-2.1-mini, does not support /v1/audio/speech; it runs on /v1/realtime over WebRTC, WebSocket or SIP (its model page). A call that posts text and gets one audio file back becomes a session: open a connection, send the text, receive the audio as it streams, close. If you stored or served the returned file (MP3, caching, a CDN), you now build that file yourself. Plan it as a rewrite of each speech call site, not an id swap.
- **transcription**: Transcription. gpt-transcribe still accepts /v1/audio/transcriptions (its model page), so a file upload usually needs only the model id changed; check every response_format and option you pass against that page. gpt-live-transcribe is for live audio and runs only on /v1/realtime/transcription_sessions.
- **text**: Text and chat. The model id changes on the same endpoint. gpt-6-luna supports /v1/chat/completions and /v1/responses (its model page); it is a reasoning model (reasoning.effort defaults to medium) and in Chat Completions function calling works only with reasoning_effort set to none. Run your own representative requests against old and new and compare output, latency and cost before you switch production traffic. For other replacements, read that model's page first.
- **endpoint**: Endpoint. /v1/audio/translations shuts down; the listed replacement /v1/realtime/translations is a streaming session, not a file upload with one answer. Other /v1 paths listed here are already shut down.

12 retiring ids in 7 files; 10 fail the check (within 90 days or already shut down).
