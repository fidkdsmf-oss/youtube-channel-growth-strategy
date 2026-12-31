"""python3 render.py            -> 4K master (2160x3840)
   python3 render.py --stills 1 5.2 ...   -> preview frames"""
import os, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
import skia
from lib import *
import scenes, facts, audio

FPS = 30
OUT = os.path.join(HERE, 'render')
TOTAL = scenes.CUTS[-1]
HITS = [scenes.SEGMENTS[0][0] + 2.0 / scenes.SEGMENTS[0][2], *scenes.CUTS[1:8], scenes.CUTS[8],
        scenes.CUTS[9] + 1.0 / scenes.SEGMENTS[9][2]]
TRACK = f'{OUT}/track.wav'  # the music; pass --track FILE once to set it
NAME = 'claude-self-edit-v2'


def base_prepare():
    os.makedirs(OUT, exist_ok=True)
    D = scenes.D
    D['title'] = scenes.title_targets()
    D['prand'] = np.random.default_rng(1).random((len(D['title']), 4))
    D['sudoku'] = facts.solve_sudoku()
    D['org'] = facts.organise()
    D['code'] = scenes.code_lines()
    shots = f'{OUT}/stills/site'
    if not os.path.exists(f'{shots}/run7.png'):
        scenes.focus.build(shots)
    D['shots'] = {n[:-4]: skia.Image.open(f'{shots}/{n}') for n in os.listdir(shots)}
    if not os.path.exists(f'{OUT}/score.wav'):
        audio.build(f'{OUT}/score.wav', scenes.events(), TRACK)


def analyse():
    """Scene 04: really measure the first 20.5 s of this edit."""
    span, fps, w, h = scenes.CUTS[4], 15, 390, 693
    surf = skia.Surface(w, h)
    frames, small, boxes = [], [], []
    for i in range(int(span * fps)):
        with surf as c:
            c.save()
            c.scale(w / W, h / H)
            scenes.draw(c, i / fps)
            c.restore()
        im = surf.makeImageSnapshot()
        a = im.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3].astype(np.float32)
        frames.append(im)
        s = a[:686:7, :385:5]  # coarse grid
        small.append(s)
        lum = s.mean(2)
        k = 12
        cs = np.pad(lum, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        box = cs[k:, k:] - cs[:-k, k:] - cs[k:, :-k] + cs[:-k, :-k]
        y, x = np.unravel_index(box.argmax(), box.shape)
        boxes.append((float(x * 5), float(y * 7), float(k * 5), float(k * 7)))
    for i in range(1, len(boxes)):  # smooth the tracking box
        boxes[i] = tuple(boxes[i - 1][j] * .7 + boxes[i][j] * .3 for j in range(4))
    # cuts: edge change ratio, the classic shot-boundary test (outlines vanish and new ones appear at once)
    def edges(im):
        g = im.toarray(colorType=skia.kRGBA_8888_ColorType)[::3, ::3, :3].astype(np.float32).mean(2)
        e = (np.abs(np.diff(g, axis=0))[:, :-1] + np.abs(np.diff(g, axis=1))[:-1]) > 24
        fat = e.copy()
        for ax in (0, 1):
            for d in (-2, -1, 1, 2):
                fat |= np.roll(e, d, ax)
        return e, fat

    E = [edges(f) for f in frames]
    diff = np.zeros(len(E))
    for i in range(1, len(E)):
        (a0, f0), (a1, f1) = E[i - 1], E[i]
        lost = (a0 & ~f1).sum() / max(150, a0.sum())
        new = (a1 & ~f0).sum() / max(150, a1.sum())
        diff[i] = max(lost, new)
    cuts = []
    for i in np.argsort(diff)[::-1]:
        if diff[i] < .75:
            break
        if all(abs(i / fps - q) > 1.0 for q in cuts):
            cuts.append(float(i / fps))
    cuts.sort()
    # palette: k-means on the pixels
    px = np.concatenate([s.reshape(-1, 3) for s in small[::6]])
    rng = np.random.default_rng(2)
    px = px[rng.choice(len(px), 12000, replace=False)]
    cen = px[rng.choice(len(px), 5, replace=False)]
    for _ in range(25):
        lab = ((px[:, None] - cen[None]) ** 2).sum(2).argmin(1)
        cen = np.array([px[lab == k].mean(0) if (lab == k).any() else cen[k] for k in range(5)])
    share = np.bincount(lab, minlength=5) / len(px)
    palette = [(tuple(int(v) for v in cen[k]), float(share[k])) for k in np.argsort(share)[::-1]]
    # sound: waveform and tempo from the score itself
    with wave.open(f'{OUT}/score.wav') as f:
        x = np.frombuffer(f.readframes(int(span * audio.SR)), '<i2').reshape(-1, 2).mean(1) / 32768
    wf = np.array([np.sqrt((b ** 2).mean()) for b in np.array_split(x, 190)])
    wf /= wf.max()
    # tempo: autocorrelation of spectral onsets, refined between samples
    hop, win = 480, np.hanning(1024)
    spec = np.log1p(10 * np.array([np.abs(np.fft.rfft(x[i:i + 1024] * win)) for i in range(0, len(x) - 1024, hop)]))
    on = np.maximum(0, np.diff(spec[:, 1:256], axis=0)).sum(1)
    on -= on.mean()
    ac = np.correlate(on, on, 'full')[len(on) - 1:]
    lags = np.arange(34, 87)  # 70..176 BPM at 100 frames a second
    k = lags[ac[lags].argmax()]
    lo, mid, hi = ac[k - 1], ac[k], ac[k + 1]
    bpm = 6000 / (k + .5 * (lo - hi) / (lo - 2 * mid + hi))
    return dict(span=span, fps=fps, frames=frames, boxes=boxes, cuts=cuts, palette=palette, wave=wf, bpm=bpm)


def prepare():
    base_prepare()
    scenes.D['analysis'] = analyse()


# ------------------------------------------------------------ finishing
def finish(dst, src, T, S, f):
    """Camera and lens: beat punch, shake, zoom blur, bloom, fringing, vignette, grain."""
    w, h = src.width(), src.height()
    hit = max([np.exp(-(T - x) / .14) for x in HITS if T >= x], default=0)
    pre = max([1 - (x - T) / .2 for x in HITS if 0 < x - T < .2], default=0)
    beat = np.exp(-((T - .045) % audio.BEAT) / .09) if scenes.CUTS[1] <= T < scenes.CUTS[8] else 0
    zoom = 1 + .012 * beat + .07 * hit + .12 * pre ** 2
    shake = 13 * hit * S
    dx, dy = shake * np.sin(T * 91), shake * np.cos(T * 77)
    samp = skia.SamplingOptions(skia.FilterMode.kLinear)

    def place(c, z, p):
        c.save()
        c.translate(w / 2 + dx, h / 2 + dy)
        c.scale(z, z)
        c.drawImage(src, -w / 2, -h / 2, samp, p)
        c.restore()

    dst.clear(C(BG))
    place(dst, zoom, skia.Paint())
    smear = max(hit ** 2 * .8, pre ** 2)
    if smear > .03:
        for k in range(1, 6):
            place(dst, zoom * (1 + .035 * k * smear), skia.Paint(Alphaf=float(.34 / (1 + k * .4) * min(1, smear * 2))))
    if hit > .12:  # colour fringe on impacts
        for chan, off in ((0, 1), (2, -1)):
            m = [0] * 20
            m[chan * 6] = 1
            m[18] = 1
            p = skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m), BlendMode=skia.BlendMode.kPlus,
                           Alphaf=float(.35 * hit))
            place(dst, zoom * (1 + off * .018 * hit), p)
    # bloom from a quarter-size copy
    qw, qh = 270, 480
    q = skia.Surface(qw, qh)
    with q as c:
        m = [2.2, 0, 0, 0, -1.45, 0, 2.2, 0, 0, -1.45, 0, 0, 2.2, 0, -1.45, 0, 0, 0, 1, 0]
        c.drawImageRect(src, skia.Rect.MakeWH(qw, qh), samp, skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m)))
    q2 = skia.Surface(qw, qh)
    with q2 as c:
        c.clear(skia.ColorBLACK)
        c.drawImage(q.makeImageSnapshot(), 0, 0, samp,
                    skia.Paint(ImageFilter=skia.ImageFilters.Blur(7, 7, skia.TileMode.kClamp)))
    dst.drawImageRect(q2.makeImageSnapshot(), skia.Rect.MakeWH(w, h), samp,
                      skia.Paint(BlendMode=skia.BlendMode.kPlus, Alphaf=.45))
    dst.save()
    dst.scale(S, S)
    vg = skia.GradientShader.MakeRadial((540, 940), 1250, [C((0, 0, 0), 0), C((0, 0, 0), 0), C((0, 0, 0), .62)],
                                        [0, .5, 1])
    if not scenes.is_card(T):  # word cards stay flat black or flat white
        dst.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=vg))
    flash = max([np.exp(-(T - x) / .07) for x in (HITS[0], HITS[-1]) if T >= x], default=0)
    if flash > .02:
        dst.drawRect(skia.Rect.MakeWH(W, H), paint((255, 214, 180), .55 * flash, blend=skia.BlendMode.kPlus))
    if T < .3:
        dst.drawRect(skia.Rect.MakeWH(W, H), paint((0, 0, 0), 1 - T / .3))
    dst.restore()
    # film grain
    g = GRAIN[f % len(GRAIN)]
    dst.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(
        Shader=g.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, samp), BlendMode=skia.BlendMode.kOverlay))


def _grain():
    out = []
    r = np.random.default_rng(4)
    for _ in range(6):
        a = np.full((512, 512, 4), 255, np.uint8)
        v = np.clip(128 + r.normal(0, 11, (512, 512)), 0, 255).astype(np.uint8)
        a[:, :, :3] = v[:, :, None]
        out.append(skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType))
    return out


GRAIN = _grain()


def frame(T, S, f):
    w, h = int(W * S), int(H * S)
    a, b = skia.Surface(w, h), skia.Surface(w, h)
    with a as c:
        c.scale(S, S)
        scenes.draw(c, T)
    with b as c:
        finish(c, a.makeImageSnapshot(), T, S, f)
    return b.makeImageSnapshot()


def part(job):
    i, f0, f1 = job
    path = f'{OUT}/parts/p{i:02d}.mp4'
    ff = subprocess.Popen(
        ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '2160x3840', '-r', str(FPS), '-i', '-',
         '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium',
         '-crf', '18', '-threads', '2', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', path],
        stdin=subprocess.PIPE)
    for f in range(f0, f1):
        ff.stdin.write(frame(f / FPS, 2, f).toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    ff.stdin.close()
    assert ff.wait() == 0
    return path


def main():
    if '--track' in sys.argv:
        i = sys.argv.index('--track')
        os.makedirs(OUT, exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', sys.argv[i + 1], '-vn', '-t', '32.773', TRACK], check=True)
        del sys.argv[i:i + 2]
        if os.path.exists(f'{OUT}/score.wav'):
            os.remove(f'{OUT}/score.wav')
    prepare()
    a = scenes.D['analysis']
    print('cuts', [round(x, 2) for x in a['cuts']], 'bpm', a['bpm'], 'sudoku', scenes.D['sudoku']['guesses'])
    if '--stills' in sys.argv:
        for s in sys.argv[sys.argv.index('--stills') + 1:]:
            frame(float(s), .5, int(float(s) * FPS)).save(f'{OUT}/stills/t{float(s):05.2f}.png', skia.kPNG)
        return
    os.makedirs(f'{OUT}/parts', exist_ok=True)
    n = int(TOTAL * FPS)
    step = 60
    jobs = [(i, f, min(n, f + step)) for i, f in enumerate(range(0, n, step))]
    with Pool(4) as pool:  # forked workers inherit the prepared data
        parts = pool.map(part, jobs, chunksize=1)
    with open(f'{OUT}/parts/list.txt', 'w') as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/parts/list.txt',
                    '-i', f'{OUT}/score.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-11:TP=-1:LRA=11', '-ar', '48000',
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart',
                    f'{OUT}/{NAME}-4k.mp4'], check=True)
    print('done')


if __name__ == '__main__':
    main()
