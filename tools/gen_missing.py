import json, pathlib, re, hashlib, subprocess, sys, time
import numpy as np
from kokoro_onnx import Kokoro
repo=pathlib.Path('.'); aud=repo/'audio'
miss=json.load(open('tools/missing.json'))
idx=json.loads((aud/'index.json').read_text())
WV=["af_heart","af_bella","af_nicole","am_michael","am_fenrir","am_puck"]; SV=["af_heart","am_michael","af_bella","am_fenrir"]
slug=lambda t: re.sub(r"[^a-z0-9]+","-",t.lower()).strip("-")[:60]
used={pathlib.Path(f).name.split('__')[0] for m in idx.values() for f in m.values()}
k=Kokoro('./kokoro-v1.0.onnx','./voices-v1.0.bin')
jobs=[('w',w,w[3:]+'.',v) for w in miss.get('uk',[]) for v in ['bf_emma','bm_george']]+[('w',w,w+'.',v) for w in miss['words'] for v in WV]+[('s',s,s,v) for s in miss['sentences'] for v in SV]
t0=time.time()
for n,(kind,text,say,v) in enumerate(jobs,1):
    st=slug(text.replace('uk:','uk-'))
    if st in used and text not in idx: st=st[:52]+'-'+hashlib.md5(text.encode()).hexdigest()[:6]
    x,sr=k.create(say,voice=v,speed=1.0,lang='en-gb' if v.startswith('b') else 'en-us'); x=np.asarray(x,np.float32)
    voiced=x[np.abs(x)>0.02]; rms=float(np.sqrt(np.mean(voiced**2))) if voiced.size else 0.1
    g=min(10**(-20/20)/rms,10**(-1/20)/max(float(np.abs(x).max()),1e-6)); x=x*g
    pad=np.zeros(int(sr*0.06),np.float32); x=np.concatenate([pad,x,pad])
    rel=f"{kind}/{st}__{v}.mp3"; dst=aud/rel; dst.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-f","s16le","-ar",str(sr),"-ac","1","-i","-","-codec:a","libmp3lame","-b:a","48k",str(dst)],input=(np.clip(x,-1,1)*32767).astype("<i2").tobytes(),check=True)
    idx.setdefault(text,{})[v]="audio/"+rel
    if n%100==0: print(n,len(jobs),round(time.time()-t0),flush=True)
for t in list(miss['words'])+list(miss['sentences']): used.add(slug(t))
(aud/'index.json').write_text(json.dumps(idx,separators=(",",":"),ensure_ascii=False))
it=json.loads((repo/'tools/items.json').read_text())
it['words']+= [w for w in miss['words'] if w not in it['words']]; it['sentences']+=[s for s in miss['sentences'] if s not in it['sentences']]
(repo/'tools/items.json').write_text(json.dumps(it,ensure_ascii=False,indent=1))
print('DONE',len(jobs))
