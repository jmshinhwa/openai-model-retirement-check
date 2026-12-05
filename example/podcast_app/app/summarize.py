import os
from openai import OpenAI

client = OpenAI()
# moved off gpt-4-turbo in 2025
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


def summarize(transcript: str) -> str:
    r = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        messages=[{"role": "user", "content": "Summarize:\n" + transcript}],
    )
    return r.choices[0].message.content
