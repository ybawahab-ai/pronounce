# Pronounce

Personal American-accent pronunciation course for an Arabic speaker: placement test, 35 units in 8 modules (consonants, vowels, words, connected speech, melody, real life, phonetics), a 48-sound IPA library, spaced Review, Listen & write, Ear challenge, Fun corner (tongue twisters, sound jokes), hints, and a calm streak/mastery layer.

Privacy: recordings stay in page memory only and are deleted when you leave; only scores and settings are saved in the browser (localStorage `pronounce-v1`). Settings has backup/restore and reset.

Offline: `sw.js` caches the app and each sound once played; Settings › "Download all sounds" saves every clip (~40 MB).

Audio (`audio/`, index in `audio/index.json`): made with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0) via kokoro-onnx. Words in 6 American voices, sentences in 4; British comparison words (`uk:` keys) in bf_emma / bm_george. US dictionary recordings (Free Dictionary API, Wiktionary, CC BY-SA) are mixed in for some words.

Adding content:
1. Edit `UNITS` in `index.html`.
2. `node tools/list_texts.js index.html audio/index.json > tools/missing.json` lists texts with no audio.
3. With kokoro-onnx and the model files (`kokoro-v1.0.onnx`, `voices-v1.0.bin` from the kokoro-onnx releases) in this folder, run `python3 tools/gen_missing.py` from the repo root. It writes MP3s and updates `audio/index.json` and `tools/items.json`.

Lessons reference zAmericanEnglish and Rachel's English on YouTube (links only; exercises are original).
