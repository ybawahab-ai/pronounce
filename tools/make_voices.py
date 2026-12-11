"""Generate Kokoro voices for the Pronounce app.
Everything stays in this folder: reads items.json and the two model files,
writes wav files to out/ and packs them into pronounce-voices.zip."""
import json, pathlib, re, sys, time, zipfile
import soundfile as sf
from kokoro_onnx import Kokoro

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
WORD_VOICES = ["af_heart", "af_bella", "af_nicole", "am_michael", "am_fenrir", "am_puck"]
SENT_VOICES = ["af_heart", "am_michael", "af_bella", "am_fenrir"]
PARA_VOICES = ["af_heart", "am_michael"]

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]

def names(texts):
    """File stem per text; texts whose slugs collide (e.g. 'It's ready.' / 'It's ready?') get a short hash."""
    from collections import Counter
    import hashlib
    c = Counter(slug(t) for t in texts)
    return {t: slug(t) if c[slug(t)] == 1 else slug(t)[:52] + "-" + hashlib.md5(t.encode()).hexdigest()[:6] for t in texts}

items = json.loads((HERE / "items.json").read_text(encoding="utf-8"))
WN, SN = names(items["words"]), names(items["sentences"])
jobs = []
for w in items["words"]:
    for v in WORD_VOICES:
        jobs.append(("w", w, w + ".", v, f"w/{WN[w]}__{v}.wav"))
for s in items["sentences"]:
    for v in SENT_VOICES:
        jobs.append(("s", s, s, v, f"s/{SN[s]}__{v}.wav"))
for v in PARA_VOICES:
    jobs.append(("p", items["paragraph"], items["paragraph"], v, f"p/paragraph__{v}.wav"))

k = Kokoro(str(HERE / "kokoro-v1.0.onnx"), str(HERE / "voices-v1.0.bin"))
manifest, t0 = [], time.time()
for i, (kind, text, say, v, f) in enumerate(jobs, 1):
    p = OUT / f
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        samples, sr = k.create(say, voice=v, speed=1.0, lang="en-us")
        sf.write(p, samples, sr)
    manifest.append({"kind": kind, "text": text, "voice": v, "file": f})
    if i % 10 == 0 or i == len(jobs):
        eta = (time.time() - t0) / i * (len(jobs) - i)
        print(f"{i}/{len(jobs)}  about {eta/60:.1f} min left", flush=True)

(OUT / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
with zipfile.ZipFile(HERE / "pronounce-voices.zip", "w", zipfile.ZIP_STORED) as z:
    for p in OUT.rglob("*"):
        if p.is_file():
            z.write(p, p.relative_to(OUT).as_posix())
print("DONE", (HERE / "pronounce-voices.zip").stat().st_size, "bytes")
