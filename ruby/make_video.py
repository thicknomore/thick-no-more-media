"""Ruby the Neurospicy Chilli - Thick No More short video maker.
usage: python3 make_video.py episode.json out.mp4
episode.json: {"hook": "...", "series": "SPICY BRAIN FACT", "source": "Royal College of Psychiatrists",
               "lines": [{"say": "text to speak in Ruby's voice", "show": "caption", "expr": "happy", "pose": "wave"},
                         {"clip": "voice/clip-ruby-from-tnm.wav", "show": "...", ...}]}
Lines with "say" are spoken with the cloned voice (Chatterbox, reference voice/ref.wav); "clip" lines use real recordings.
expr: happy|thinking|concerned|surprised|cheeky   pose: wave|point|hips
env: VOICE_DIR (default ./voice), FONTS (node_modules/@fontsource dir), SHOES (trainers)."""
import sys, os, math, json, random, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, soundfile as sf
from ruby_character import ruby_svg
from playwright.sync_api import sync_playwright

ep = json.load(open(sys.argv[1])); OUT = os.path.abspath(sys.argv[2])
VOICE = os.environ.get("VOICE_DIR", os.path.join(HERE, "voice"))
F = os.environ.get("FONTS", os.path.join(HERE, "node_modules/@fontsource"))
SHOES = os.environ.get("SHOES", "trainers")
SR = 24000; FPS = 30; IN = 1.0; GAP = 0.18; HOLD = 0.35; EXIT = 0.7
TMP = tempfile.mkdtemp()

def load(path):
    p = path if os.path.isabs(path) else os.path.join(VOICE, os.path.basename(path)) if not os.path.exists(path) else path
    out = os.path.join(TMP, "l.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-ar", str(SR), "-ac", "1", out], check=True)
    s, _ = sf.read(out); return s.astype(np.float32)

# ---- voice
lines = ep["lines"]
if any("say" in ln and "clip" not in ln for ln in lines):
    import torch, torchaudio as ta
    from chatterbox.tts import ChatterboxTTS
    torch.manual_seed(7)
    model = None
    for i, ln in enumerate(lines):
        if "clip" in ln or "say" not in ln: continue
        text = ln["say"].replace("ADHD", "A-D-H-D")
        import hashlib; key = hashlib.md5(f"{text}|{ln.get('exag',0.6)}".encode()).hexdigest()[:12]
        cache = os.path.join(os.environ.get("VOICE_CACHE", os.path.join(HERE, ".voice_cache")), key + ".wav")
        if os.path.exists(cache): ln["clip"] = cache; continue
        if model is None: model = ChatterboxTTS.from_pretrained(device="cpu")
        wav = model.generate(text, audio_prompt_path=os.path.join(VOICE, "ref.wav"), exaggeration=ln.get("exag", 0.6), cfg_weight=0.5)
        raw = os.path.join(TMP, f"raw{i}.wav"); ta.save(raw, wav, model.sr)
        fin = os.path.join(TMP, f"line{i}.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", str(SR), "-ac", "1", fin], check=True)
        os.makedirs(os.path.dirname(cache), exist_ok=True); subprocess.run(["cp", fin, cache], check=True)
        ln["clip"] = fin
chunks = [np.zeros(int(IN * SR))]; segs = []; t = IN
for ln in lines:
    s = load(ln["clip"]); d = len(s) / SR
    segs.append((t, t + d, ln["show"], ln.get("expr", "happy"), ln.get("pose", "wave")))
    chunks += [s, np.zeros(int(GAP * SR))]; t += d + GAP
talk_end = t; chunks.append(np.zeros(int((HOLD + EXIT + 0.3) * SR))); voice = np.concatenate(chunks)
T = len(voice) / SR; N = int(T * FPS); ex0 = talk_end + HOLD

# ---- sound effects (generated)
rng = np.random.default_rng(3)
def bandnoise(n, lo, hi):
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y / np.abs(y).max()
def whoosh(dur):
    n = int(dur * SR); e = np.sin(np.linspace(0, math.pi, n)) ** 2; return bandnoise(n, 300, 3000) * e * 0.25
def skid(dur):
    n = int(dur * SR); tt = np.arange(n) / SR; e = np.exp(-tt * 4) * (1 - np.exp(-tt * 60))
    f0 = 2100 + 120 * np.sin(2 * math.pi * 13 * tt)
    tone = sum(np.sin(2 * math.pi * np.cumsum(f0 * k) / SR) / k for k in (1, 1.5, 2.02))
    return (0.10 * tone + 0.12 * bandnoise(n, 1500, 6000)) * e
sfx = np.zeros(len(voice))
def add(y, at): i = int(at * SR); sfx[i:i + len(y)] += y[:len(sfx) - i]
add(whoosh(0.6), 0.0); add(skid(0.55), 0.45); add(whoosh(0.55), ex0)
mix = voice + sfx; mix /= max(1, np.abs(mix).max() / 0.95); MIX = os.path.join(TMP, "mix.wav"); sf.write(MIX, mix, SR)
env = np.array([np.sqrt(np.mean(voice[int(f / FPS * SR):int((f + 1) / FPS * SR)] ** 2)) for f in range(N)])
env /= np.percentile(env, 95) + 1e-9

# ---- motion
X0 = 170
def ease_out(u): return 1 - (1 - u) ** 3
def motion(t):
    if t < 0.6: u = t / 0.6; return (1 - ease_out(u)) * 1300, -6, 6 * (1 - u), 1 - u * 0.6, None
    if t < IN: u = (t - 0.6) / (IN - 0.6); return 0, 16 * math.cos(u * math.pi * 1.5) * (1 - u), 0, 0.3 * (1 - u), u
    if t < ex0: return 0, 3 * math.sin((t - IN) * 2.0), 0, 0, (None if t > IN + 0.35 else 1 + (t - IN) / 0.35)
    u = min(1, (t - ex0) / EXIT)
    if u < 0.25: return 30 * (u / 0.25), -10 * (u / 0.25), 0, 0, None
    v = (u - 0.25) / 0.75; return 30 - 1500 * v ** 2, -14, 6 * v, v, None

def chunks_of(words, maxc=26):
    out, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > maxc: out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out

esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
css = f"""@font-face{{font-family:Anton;src:url(file://{F}/anton/files/anton-latin-400-normal.woff2)}}
@font-face{{font-family:Mont;font-weight:700;src:url(file://{F}/montserrat/files/montserrat-latin-700-normal.woff2)}}
*{{margin:0}}body{{width:1080px;height:1920px;background:#111;overflow:hidden;position:relative;font-family:Mont}}
.top{{position:absolute;top:64px;left:70px;right:70px;display:flex;justify-content:space-between;color:#FFC107;font-weight:700;font-size:32px;letter-spacing:4px}}
.chip{{position:absolute;top:150px;left:70px;background:#FFC107;color:#111;font-weight:700;font-size:30px;letter-spacing:3px;padding:10px 22px;border-radius:40px}}
.hook{{position:absolute;top:230px;left:70px;right:70px;font-family:Anton;text-transform:uppercase;font-size:96px;line-height:1.02;color:#FFC107}}
.cap{{position:absolute;bottom:1045px;left:70px;right:70px;font-family:Anton;text-transform:uppercase;font-size:124px;line-height:1.02;color:#F4F2EE;z-index:3}}
.k{{color:#FFC107}}
.ch{{position:absolute;left:{X0}px;bottom:70px;z-index:2}}
.sl{{position:absolute;height:10px;border-radius:5px;background:#FFC107}}
.dust{{position:absolute;border-radius:50%;background:#F4F2EE;filter:blur(8px)}}
.src{{position:absolute;bottom:74px;left:70px;color:#F4F2EE;font-weight:700;font-size:32px;opacity:.85;z-index:3}}
.tag{{position:absolute;bottom:22px;left:0;right:0;text-align:center;color:#FFC107;font-weight:700;font-size:30px}}"""
src = f"<div class='src'>Source: {esc(ep['source'])}</div>" if ep.get("source") else ""
html = os.path.join(TMP, "v.html")
open(html, "w").write(f"<html><head><style>{css}</style></head><body><div class='top'><span>THICK NO MORE</span><span>NEUROSPICY</span></div>"
                      f"<div class='chip'>{esc(ep.get('series','SPICY BRAIN FACT')).upper()}</div><div class='hook'>{esc(ep['hook'])}</div>"
                      f"<div class='cap' id='c'></div><div id='fx'></div><div class='ch' id='h'></div>{src}<div class='tag'>Real stories. Real people. Real change.</div></body></html>")
fd = os.path.join(TMP, "frames"); os.makedirs(fd)
random.seed(2)
SPEED = [(1230, 380), (1330, 260), (1270, 330), (1390, 220), (1250, 300)]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.goto("file://" + html); pg.wait_for_timeout(500)
    for f in range(N):
        t = f / FPS; dx, tilt, blur, ls, dust = motion(t)
        cur = None
        for sg in segs:
            if t >= sg[0] - 0.05: cur = sg
        cap = ""
        if cur and t < ex0:
            s0, s1, show = cur[:3]; w = show.split()
            n = min(len(w), max(1, math.ceil((t - s0) / (s1 - s0) * len(w) + 0.3)))
            done = 0
            for ch in chunks_of(w):
                if done + len(ch) >= n:
                    k = n - done
                    cap = " ".join(f"<span class='k'>{esc(x)}</span>" if (i == k - 1 and t < s1) else esc(x) for i, x in enumerate(ch[:k])); break
                done += len(ch)
        e = env[f] if f < len(env) else 0
        talking = IN <= t < talk_end
        mouth = ("closed" if e < 0.12 else "small" if e < 0.4 else ("oo" if f % 9 == 0 else "open") if e < 0.8 else "wide") if talking else ("wide" if t < IN else "open")
        blink = talking and (f % 100) in (0, 1, 2)
        fx = ""
        if ls > 0.02:
            for (y0, l0) in SPEED:
                x = X0 + dx + (620 if t < ex0 else 560)
                fx += f"<div class='sl' style='top:{y0}px;left:{x + random.randint(0, 40):.0f}px;width:{int(l0 * ls)}px;opacity:{0.85 * ls:.2f}'></div>"
        if dust is not None:
            u = min(dust, 2) / 2
            for i, (ox, sz) in enumerate([(560, 70), (640, 90), (720, 60), (820, 80), (500, 50)]):
                r = sz * (0.5 + u * 1.4)
                fx += f"<div class='dust' style='left:{ox + i * 60 * u - r / 2:.0f}px;top:{1830 - r / 2 - u * 60:.0f}px;width:{r:.0f}px;height:{r:.0f}px;opacity:{0.45 * (1 - u) ** 1.5:.2f}'></div>"
        ex, po = (cur[3], cur[4]) if cur and t < ex0 else ("happy", "wave")
        svg = ruby_svg(mouth, blink, tilt, ex, po, shoes=SHOES, w=700, h=1050)
        pg.evaluate("([c,h,fx,tr,bl])=>{document.getElementById('c').innerHTML=c;const H=document.getElementById('h');H.innerHTML=h;H.style.transform=tr;H.style.filter=bl;document.getElementById('fx').innerHTML=fx}",
                    [cap, svg, fx, f"translateX({dx:.0f}px)", f"blur({blur:.1f}px)" if blur > 0.3 else "none"])
        pg.screenshot(path=f"{fd}/f{f:04d}.jpg", type="jpeg", quality=90)
    b.close()
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{fd}/f%04d.jpg", "-i", MIX, "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", OUT], check=True)
print(f"done {OUT} {T:.1f}s")
