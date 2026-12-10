# Pronounce

Personal American-accent pronunciation practice (placement test, P vs B, short front vowels).
Recordings stay in page memory only and are deleted when the session ends; only scores are saved in the browser.

Audio:
- `audio/` — American voices pre-made with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0) via kokoro-onnx: every drill word in 6 voices (af_heart, af_bella, af_nicole, am_michael, am_fenrir, am_puck), sentences in 4, the placement paragraph in 2. `audio/index.json` maps each text to its files. Listening rounds pick a random voice.
- US recordings from the Free Dictionary API (Wiktionary contributors, CC BY-SA) are mixed in when available.
- The phone's own voices are used only when a file is missing (for example, a new word added before its audio is generated).

To add audio for new drill items: put the words/sentences in `tools/items.json`, run `tools/make_voices.py` with kokoro-onnx, then convert the WAVs to MP3 and rebuild `audio/index.json` (see `tools/convert.py`).

Lessons reference zAmericanEnglish on YouTube.
