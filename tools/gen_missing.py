"""Make the audio the app still lacks (tools/missing.json from list_texts.js) and re-record texts given with --redo.
Run from the repo folder: python tools/gen_missing.py MODEL_DIR WORK_DIR PART PARTS   (several parts can run side by side)
then once:                python tools/gen_missing.py --merge WORK_DIR
missing.json: {"words":[...],"sentences":[...],"redo":[...],"weak":[...]}; re-recorded clips get a new file name (-r2),
because phones keep old files for good."""
import json, pathlib, re, hashlib, subprocess, sys
aud = pathlib.Path("audio")
WV = ["af_heart", "af_bella", "af_nicole", "am_michael", "am_fenrir", "am_puck"]; SV = ["af_heart", "am_michael", "af_bella", "am_fenrir"]
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]
miss = json.loads(pathlib.Path("tools/missing.json").read_text()); idx = json.loads((aud / "index.json").read_text())
redo = miss.get("redo", []); used = {pathlib.Path(f).name.split("__")[0] for m in idx.values() for f in m.values()}
jobs = []
for t in miss["words"] + miss["sentences"] + redo:
    sent = t[-1] in ".?!"; st = slug(t)
    if t in redo: st = pathlib.Path(next(iter(idx[t].values()))).name.split("__")[0]; st = re.sub(r"-r\d+$", "", st) + "-r2"
    elif st in used: st = st[:52] + "-" + hashlib.md5(t.encode()).hexdigest()[:6]
    used.add(st)
    for v in SV if sent else WV: jobs.append((t, v, f"{'s' if sent else 'w'}/{st}__{v}.mp3"))
if sys.argv[1] == "--merge":
    work = pathlib.Path(sys.argv[2])
    for t in redo:
        for f in idx[t].values(): pathlib.Path(f).unlink(missing_ok=True)
        idx[t] = {}
    for t, v, rel in jobs:
        (aud / rel).write_bytes((work / rel).read_bytes()); idx.setdefault(t, {})[v] = "audio/" + rel
    (aud / "index.json").write_text(json.dumps(idx, separators=(",", ":"), ensure_ascii=False))
    p = pathlib.Path("tools/items.json"); it = json.loads(p.read_text())
    for k in ("words", "sentences"): it[k] += [w for w in miss[k] if w not in it[k]]
    p.write_text(json.dumps(it, ensure_ascii=False, indent=1)); print("merged", len(jobs)); sys.exit()
import numpy as np, onnxruntime as ort
from kokoro_onnx import Kokoro
from say_fixes import speak
md, work, part, parts = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
o = ort.SessionOptions(); o.intra_op_num_threads = 1
k = Kokoro.from_session(ort.InferenceSession(str(md / "kokoro-v1.0.onnx"), o, providers=["CPUExecutionProvider"]), str(md / "voices-v1.0.bin"))
weak = set(miss.get("weak", []))
for t, v, rel in jobs[part::parts]:
    dst = work / rel
    if dst.exists(): continue
    x, sr = speak(k, k.tokenizer, t, v, t in weak)
    voiced = x[np.abs(x) > 0.02]; rms = float(np.sqrt(np.mean(voiced ** 2))) if voiced.size else 0.1
    x = x * min(10 ** (-20 / 20) / rms, 10 ** (-1 / 20) / max(float(np.abs(x).max()), 1e-6))
    pad = np.zeros(int(sr * 0.06), np.float32); x = np.concatenate([pad, x, pad])
    dst.parent.mkdir(parents=True, exist_ok=True); tmp = dst.with_suffix(".part")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", "-codec:a", "libmp3lame", "-b:a", "48k", "-f", "mp3", str(tmp)], input=(np.clip(x, -1, 1) * 32767).astype("<i2").tobytes(), check=True)
    tmp.rename(dst)
print("DONE", part)
