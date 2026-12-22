# Pronounce

Personal American-accent pronunciation course for an Arabic speaker: placement test, 36 units in 8 modules (consonants, vowels, words, connected speech, melody, real life, phonetics), a 48-sound IPA library with step-by-step help for the hard sounds, spaced Review, Listen & write, Ear challenge, Fun corner (tongue twisters, sound jokes), hints, and a calm streak/mastery layer.

Privacy: recordings stay in page memory only and are deleted when you leave; only scores and settings are saved in the browser (localStorage `pronounce-v1`). Settings has backup/restore and reset.

Offline: `sw.js` caches the app and each sound once played; Settings › "Download all sounds" saves every clip (~50 MB).

Audio (`audio/`, index in `audio/index.json`): made with [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0) via kokoro-onnx. Words in 6 American voices, sentences in 4; British comparison words (`uk:` keys) in bf_emma / bm_george. US dictionary recordings (Free Dictionary API, Wiktionary, CC BY-SA) are mixed in for some words.

Adding content:
1. Edit `UNITS` in `index.html`.
2. `node tools/list_texts.js index.html audio/index.json > tools/missing.json` lists texts with no audio.
3. If a text is spoken wrongly by default, correct it in `tools/say_fixes.py` (sounds, `RISE` for questions that must rise, `PAUSED` for real pauses at commas). To re-record a text the app already has, add it to `"redo"` in `tools/missing.json`.
4. With kokoro-onnx, praat-parselmouth, ffmpeg and the Kokoro model files, run from the repo root: `python tools/gen_missing.py MODEL_DIR WORK_DIR 0 1`, then `python tools/gen_missing.py --merge WORK_DIR`. It writes the MP3s and updates `audio/index.json` and `tools/items.json`. Don't commit `tools/missing.json`.

Sound help (`GUIDE` in `index.html`) is written for this app. Mouth positions were checked against [Tools for Clear Speech](https://tfcs.baruch.cuny.edu/l/), [Rachel's English](https://rachelsenglish.com/l-consonant/), [Hadar Shemesh](https://hadarshemesh.com/transcript/ng-sound-in-english-transcript/), [Iowa State's Teaching Pronunciation](https://iastate.pressbooks.pub/teachingpronunciation/?p=66), [American English Phonetics](https://opentextbooks.rug.nl/americanenglishphonetics2/chapter/6-3-5-ga-%C9%9B-and-ae/) and a [clinical review of R](https://pmc.ncbi.nlm.nih.gov/articles/PMC7842851).

Lessons reference zAmericanEnglish and Rachel's English on YouTube (links only; exercises are original).
