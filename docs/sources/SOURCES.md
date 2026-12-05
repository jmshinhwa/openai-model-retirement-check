# Sources (read 2026-12-05 09:50 UTC)

| File | URL | What it proves |
|---|---|---|
| deprecations_2026-12-05.md | https://developers.openai.com/api/docs/deprecations.md | Every shutdown date, affected id and recommended replacement (the markdown copy OpenAI publishes of the page below). The scanner's embedded table is parsed from this file; `tests/test_scan.py` fails if they differ. |
| openai_deprecations_2026-12-05T0950Z.html / .txt | https://platform.openai.com/docs/deprecations (redirects to developers.openai.com/api/docs/deprecations) | The same page as served in a browser, raw HTML and extracted text. |
| model_gpt-4o / gpt-4o-mini / gpt-4.1 / gpt-4.1-mini_2026-12-05.md | https://developers.openai.com/api/docs/models/<id>.md | The bare alias points to a snapshot that the deprecations table lists ("Default snapshot"), status Deprecated. |
| model_tts-1 / gpt-4o-mini-tts / whisper-1_2026-12-05.md | same pattern | Endpoints the retiring audio models use (/v1/audio/speech, /v1/audio/transcriptions). |
| model_gpt-realtime-2.1-mini_2026-12-05.md | same pattern | The speech replacement supports /v1/realtime only (WebRTC, WebSocket, SIP); /v1/audio/speech: Not supported. |
| model_gpt-transcribe / gpt-live-transcribe_2026-12-05.md | same pattern | gpt-transcribe supports /v1/audio/transcriptions; gpt-live-transcribe supports /v1/realtime/transcription_sessions only. |
| model_gpt-6-luna_2026-12-05.md | same pattern | The text replacement supports /v1/chat/completions and /v1/responses; function calling in Chat Completions only with reasoning_effort none. |
