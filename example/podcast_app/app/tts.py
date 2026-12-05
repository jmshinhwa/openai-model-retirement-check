from openai import OpenAI

client = OpenAI()
VOICE_MODEL = "tts-1-hd"


def narrate(text: str, path: str) -> str:
    # one request per chunk, MP3 back, cached on disk
    with client.audio.speech.with_streaming_response.create(model=VOICE_MODEL, voice="alloy", input=text) as r:
        r.stream_to_file(path)
    return path
