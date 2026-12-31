"""Монтаж: кадры сцен → перелистывание страниц, цвет, свечение, субтитры, финальная подпись → out/film.mp4
   python post.py            — полный фильм 1080×1920
   python post.py --stills 3,20,90 --out dir  — отдельные кадры для проверки"""
import argparse, os, subprocess, math, glob
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from film import cues
ROOT = os.path.dirname(os.path.abspath(__file__)); W, H, FPS = 1080, 1920, 24; S = cues.starts(); FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
cv2.setNumThreads(2); clamp = lambda v: max(0., min(1., v)); smooth = lambda k: clamp(k) ** 2 * (3 - 2 * clamp(k))
rng = np.random.default_rng(3); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - .20 * np.clip(((xx - W / 2) / (W * .72)) ** 2 + ((yy - H / 2) / (H * .66)) ** 2 - .25, 0, 1))[..., None]
PAPER = 1 + .013 * np.clip(cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.6) * 2.2 + cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 9) * 9, -2, 2)[..., None]
GRAIN = [(rng.standard_normal((H, W, 1)) * .009).astype(np.float32) for _ in range(6)]
SRC = f'{ROOT}/out/frames'
EP = os.environ.get('EP'); PFX, OUT = ('ep_', 'episode2.mp4') if EP else ('', 'film.mp4')
def load(sc, f):
    n = round(cues.DUR[sc] * FPS) - 1; f = min(max(f, 0), n)
    if sc in cues.CLIPS: sc, off = cues.CLIPS[sc]; f += round(off * FPS)
    p = f'{SRC}/{sc}/{f:05d}.jpg'
    if not os.path.exists(p):                                # для предпросмотра — ближайший готовый кадр
        c = glob.glob(f'{SRC}/{sc}/?????.jpg'); p = min(c, key=lambda q: abs(int(q[-9:-4]) - f))
    im = cv2.imread(p); b = 1.12 if im.shape[0] >= H else 1.45; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[0] != H else im; x = cv2.GaussianBlur(im, (0, 0), 1.4); return np.clip(cv2.addWeighted(im, b, x, 1 - b, 0), 0, 255).astype(np.float32) / 255
def sunlight(x, f):
    """Солнце в кадре: тёплый ореол и лучи, которые пробиваются между домами и листвой."""
    p = f'{SRC}/s8/{f:05d}.sun'
    if not os.path.exists(p): return x
    u, v = map(float, open(p).read().split()); w, h = W // 6, H // 6; cx, cy = u * w, (1 - v) * h; s = cv2.resize(x, (w, h), interpolation=cv2.INTER_AREA); yy_, xx_ = np.mgrid[0:h, 0:w].astype(np.float32); r2 = ((xx_ - cx) ** 2 + (yy_ - cy) ** 2) / h ** 2
    m = np.clip(s.mean(2) - .62, 0, 1) * 2.4 * np.exp(-r2 / .05); m = m.astype(np.float32)
    for k in (1.06, 1.13, 1.27, 1.6): m = (m + cv2.warpAffine(m, np.float32([[k, 0, cx * (1 - k)], [0, k, cy * (1 - k)]]), (w, h))) * .56
    g = cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.6) * .55 + (.30 * np.exp(-r2 / .012) + .20 * np.exp(-r2 / .11)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
    return 1 - (1 - x) * (1 - np.clip(g * np.array([.34, .72, 1.], np.float32), 0, 1))
def turn(a, b, p):
    """Страница a загибается цилиндром справа налево, открывая b."""
    q = smooth(p); R = W * .13; tilt = .22 * (1 - q * .6); x = xx + (yy - H / 2) * tilt; X0 = W * (1.22 - 1.62 * q) - 0
    d = x - X0; out = b * (1 - .55 * np.exp(-np.maximum(d - R, 0) / (W * .07)) * (1 - q * .5))[..., None]; back = np.array([.80, .90, .955], np.float32)
    def tex(u): return cv2.remap(a, (u - (yy - H / 2) * tilt).astype(np.float32), yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    lim = W + (yy - H / 2) * tilt                            # край страницы в наклонных координатах
    fr = d < 0; sh = np.clip(1 - .35 * np.exp(d / (W * .05)), 0, 1)[..., None]; out = np.where(fr[..., None], a * sh, out)
    c = (d >= 0) & (d <= R); s_ = np.arcsin(np.clip(d / R, 0, 1)); u1 = X0 + R * s_; m = c & (u1 <= lim); out = np.where(m[..., None], tex(u1) * (1 - .45 * np.clip(d / R, 0, 1))[..., None], out)
    u2 = np.where(d >= 0, X0 + R * (np.pi - s_), X0 + np.pi * R - d); m = (d <= R) & (u2 <= lim) & (u2 >= 0)
    lit = np.where(d >= 0, .72 + .28 * (1 - np.clip(d / R, 0, 1)), 1.) - .16 * np.exp(-np.abs(d + R * .4) / (R * .5)); bk = (tex(u2) * .10 + back * .90) * lit[..., None]
    e = np.clip((lim - u2) / 30, 0, 1); shade = (m == 0) & (d < 0) & (u2 - lim < W * .06); out = np.where(shade[..., None], out * (1 - .4 * np.exp(-(u2 - lim) / (W * .02)))[..., None], out); return np.where(m[..., None], bk * (.88 + .12 * e)[..., None], out)
def grade(x, sc, t, i):
    g = cv2.GaussianBlur(cv2.resize(np.clip(x - .62, 0, 1), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 11); g = cv2.resize(g, (W, H)); dream = smooth((t - 3.7) / .6) * (1 - smooth((t - 8.0) / .5)) if sc == 's6' else 0.; sunset = 1. if sc == 's8' else 0.
    if dream > 0: soft = cv2.resize(cv2.GaussianBlur(cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H)); x = x * (1 - .28 * dream) + (1 - (1 - x) * (1 - soft * .55)) * .28 * dream * 1.12
    x = 1 - (1 - x) * (1 - g * np.array([.55, .8, 1.], np.float32) * (.55 + .3 * dream + .45 * sunset)); l = x @ np.array([.114, .587, .299], np.float32); x = l[..., None] + (x - l[..., None]) * (1.05 + .06 * sunset)
    x = x * np.array([.955 - .05 * sunset, 1.0, 1.03 + .03 * sunset], np.float32) + np.array([.012, .014, .02], np.float32); return np.clip(x * VIG * PAPER + GRAIN[i % 6], 0, 1)
_txt = {}
def layer(key, draw):
    if key not in _txt:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(im); a = np.asarray(im).astype(np.float32) / 255; ys = np.where(a[..., 3].any(1))[0]; y0, y1 = (ys[0], ys[-1] + 1) if len(ys) else (0, 1); _txt[key] = (y0, y1, a[y0:y1, :, 2::-1], a[y0:y1, :, 3:])
    return _txt[key]
def blend(x, L, k):
    y0, y1, c, a = L; x[y0:y1] = x[y0:y1] * (1 - a * k) + c * a * k; return x
def wrap(s, f, w):
    L, c = [], ''
    for q in s.split():
        n = (c + ' ' + q).strip()
        if f.getlength(n) > w and c: L.append(c); c = q
        else: c = n
    return L + [c]
def outlined(im, lines, f, y, fill, st, lh, sh=.6, only=None):
    d = Image.new('RGBA', im.size, (0, 0, 0, 0)); D = ImageDraw.Draw(d)
    for i, s in enumerate(lines): D.text((W / 2, y + i * lh), s, font=f, anchor='mm', fill=(40, 22, 12, int(255 * sh)), stroke_width=st + 5, stroke_fill=(40, 22, 12, int(255 * sh)))
    im.alpha_composite(d.filter(ImageFilter.GaussianBlur(9))); D = ImageDraw.Draw(im); [D.text((W / 2, y + i * lh), s, font=f, anchor='mm', fill=fill, stroke_width=st, stroke_fill=(74, 44, 26, 255)) for i, s in enumerate(lines)]
def sub(s):
    f = ImageFont.truetype(FONT, 54); L = wrap(s, f, 900); return layer('s' + s, lambda im: outlined(im, L, f, 1560 - (len(L) - 1) * 34, (255, 246, 226, 255), 4, 70))
FIN = [[('Иногда', 16.15), ('один', 16.8)], [('ужасный', 17.12), ('день', 17.68)], [('может', 18.56), ('подарить', 18.8), ('тебе', 19.2)], [('целую', 19.6), ('жизнь', 20.08), ('счастья', 20.48)]]
def final(x, t):
    f = ImageFont.truetype(FONT, 66); t0 = 9.6 - 16.07
    for i, L in enumerate(FIN):
        tot = f.getlength(' '.join(w for w, _ in L)); px = W / 2 - tot / 2
        for w, a in L:
            def dr(im, w=w, px=px, i=i, f=f if True else None):
                d = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(d).text((px, 290 + i * 98), w, font=f, anchor='lm', fill=(60, 30, 20, 150), stroke_width=9, stroke_fill=(60, 30, 20, 150)); im.alpha_composite(d.filter(ImageFilter.GaussianBlur(10))); ImageDraw.Draw(im).text((px, 290 + i * 98), w, font=f, anchor='lm', fill=(255, 244, 218, 255), stroke_width=3, stroke_fill=(92, 52, 30, 255))
            k = smooth((t - a - t0 + .1) / .45); k and blend(x, layer(f'f{i}{w}', dr), k); px += f.getlength(w + ' ')
    return x
def frame(i):
    T = i / FPS; cur = [s for s in cues.ORDER if T >= S[s] - 1e-6][-1]; k = cues.ORDER.index(cur); t = T - S[cur]; x = load(cur, round(t * FPS)); x = sunlight(x, round(t * FPS)) if cur == 's8' else x
    x = grade(x, cur, t, i)
    if k and t < cues.TURN:
        pv = cues.ORDER[k - 1]; tp = T - S[pv]; y = grade(load(pv, round(tp * FPS)), pv, tp, i); p = t / cues.TURN; x = (y * (1 - smooth(p * 1.6)) + x * smooth(p * 1.6)) if cur in cues.SOFT else turn(y, x, p)
    for sc, t0, f, a, b, who, s in cues.VOICE:
        q = T - S[sc] - t0
        if s and -.05 < q < b - a + .35: blend(x, sub(s), smooth((q + .05) / .15) * (1 - smooth((q - (b - a) - .1) / .25)))
    if cur == 's8': final(x, t)
    if cur == 'e_end':
        k_ = smooth((t - 8.6) / .9)
        if k_: f_ = ImageFont.truetype(FONT, 68); blend(x, layer('tbc', lambda im: outlined(im, ['Продолжение следует…'], f_, 1500, (255, 236, 196, 255), 3, 80)), k_)
    e = smooth((T - cues.TOTAL + .7) / .65); s_ = 1 - smooth(T / .5); cream = np.array([.16, .07, .05] if EP else [.80, .91, .97], np.float32); return np.clip((x * (1 - e) + cream * e) * (1 - s_), 0, 1)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--stills'); p.add_argument('--out', default=f'{ROOT}/out'); p.add_argument('--src'); p.add_argument('--part', default=''); a = p.parse_args(); SRC = a.src or SRC; NF = round(cues.TOTAL * FPS)
    if a.stills:
        for s in a.stills.split(','): cv2.imwrite(f'{a.out}/st_{float(s):06.2f}.jpg', frame(round(float(s) * FPS)) * 255)
    elif a.part:                                             # часть k/n без звука (для параллельной сборки)
        k, n = map(int, a.part.split('/')); r = range(NF * k // n, NF * (k + 1) // n); P = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'hqdn3d=1.2:1:3:3', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', '-threads', '1', f'{ROOT}/out/{PFX}part{k}.mp4'], stdin=subprocess.PIPE)
        for i in r: P.stdin.write((frame(i) * 255).astype(np.uint8).tobytes())
        P.stdin.close(); raise SystemExit(P.wait())
    else:
        n = 4; ps = [subprocess.Popen([os.sys.executable, __file__, '--part', f'{k}/{n}']) for k in range(n)]; assert not any(q.wait() for q in ps); open(f'{ROOT}/out/{PFX}list.txt', 'w').write(''.join(f"file '{PFX}part{k}.mp4'\n" for k in range(n)))
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', f'{ROOT}/out/{PFX}list.txt', '-i', f"{ROOT}/out/{'audio_ep' if EP else 'audio'}.wav", '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', f'{ROOT}/out/{OUT}']); print('готово:', f'{ROOT}/out/{OUT}')
