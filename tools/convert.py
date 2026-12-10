"""Turn the Kokoro WAV zip into normalized MP3s + audio/index.json for the app."""
import io, json, subprocess, sys, wave, zipfile, pathlib
import numpy as np

zp, outdir = sys.argv[1], pathlib.Path(sys.argv[2])
z = zipfile.ZipFile(zp)
man = json.loads(z.read("manifest.json"))
index, total = {}, 0
for m in man:
    with wave.open(io.BytesIO(z.read(m["file"]))) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        assert ch == 1 and sw == 2, (m, ch, sw)
        x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768
    # equal loudness across voices: RMS of the voiced part to -20 dBFS, peak capped at -1 dBFS
    voiced = x[np.abs(x) > 0.02]
    rms = float(np.sqrt(np.mean(voiced ** 2))) if voiced.size else 0.1
    g = min(10 ** (-20 / 20) / rms, 10 ** (-1 / 20) / max(float(np.abs(x).max()), 1e-6))
    x = x * g
    pad = np.zeros(int(sr * 0.06), np.float32)  # short lead-in so phones don't clip the first sound
    x = np.concatenate([pad, x, pad])
    rel = m["file"].rsplit(".", 1)[0] + ".mp3"
    dst = outdir / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                    "-codec:a", "libmp3lame", "-b:a", "48k", str(dst)], input=pcm, check=True)
    total += dst.stat().st_size
    index.setdefault(m["text"], {})[m["voice"]] = "audio/" + rel
(outdir / "index.json").write_text(json.dumps(index, separators=(",", ":"), ensure_ascii=False))
print(len(man), "files,", len(index), "texts,", round(total / 1e6, 2), "MB")
