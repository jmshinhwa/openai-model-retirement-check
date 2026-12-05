import OpenAI from "openai";
import fs from "node:fs";

const openai = new OpenAI();

export async function transcribe(file: string) {
  const r = await openai.audio.transcriptions.create({ model: "whisper-1", file: fs.createReadStream(file) });
  return r.text;
}

export async function toEnglish(file: string) {
  // non-English episodes
  const r = await fetch("https://api.openai.com/v1/audio/translations", { method: "POST", body: form(file) });
  return r.json();
}
declare function form(f: string): FormData;
