"""Помощники сцен: речь по звуковой волне, мокрая одежда, капли на лице, хваты."""
import os
from .core import *
from .actor import *
from .props import *
from . import sets, cues
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_env = {}
def env(f, t):
    """Громкость реплики (0…1) в момент t файла — из неё строится движение губ."""
    if f not in _env:
        import soundfile as sf
        x, sr = sf.read(f'{ROOT}/audio/voice/{f}.mp3'); x = x if x.ndim == 1 else x.mean(1); n = sr // 100; k = len(x) // n; r = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1)); r = np.convolve(r, np.hanning(7) / np.hanning(7).sum(), 'same'); _env[f] = np.clip(r / np.percentile(r[r > r.max() * .1], 85), 0, 1.25)
    e = _env[f]; i = t * 100; return float(np.interp(i, np.arange(len(e)), e)) if 0 <= i < len(e) else 0.
def talk(A, scene, who, t, gain=1.):
    """Добавляет к выражению лица артикуляцию текущей реплики."""
    for sc, t0, f, a, b, w, _ in cues.VOICE:
        if sc == scene and w == who and t0 - .05 < t < t0 + b - a + .1:
            q = t - t0 + a; v = env(f, q) * gain; F = dict(A.face); u = .5 + .5 * math.sin(q * 21 + math.sin(q * 9) * 2); F['open'] = max(F['open'] * (1 - min(1, v * 2)), v * (.34 + .3 * u)); F['rnd'] = clamp(F['rnd'] * .5 + v * .28 * (1 - u)); F['teeth'] = max(F.get('teeth', 0), .7 * u); F['w'] = lerp(F['w'], .95, .5); F['brow'] = F['brow'] + v * .12; A.face = F; A.head[0] += .035 * v * math.sin(q * 5); A.head[2] += .02 * math.sin(q * 3.1) * min(1, v)
    return A
STYLE = {   # манера смеха: выражение, базовое открытие рта, запрокидывание, встряска плеч, качание, наклон корпуса
    'laughM': dict(face='laughM', base=.22, back=.2, sh=.05, roll=.05, bend=.06), 'laughF': dict(face='laughF', base=.3, back=.12, sh=.04, roll=.09, bend=-.12), 'giggle': dict(face='giggle', base=.1, back=-.07, sh=.045, roll=.08, bend=-.06),
    'chuckle': dict(face='chuckle', base=.1, back=.05, sh=.03, roll=.03, bend=.02), 'gasp': dict(face='gasp', base=.45, back=.1, sh=.05, roll=0., bend=.08)}
def laugh(A, scene, who, t, k=1.):
    """Смех по звуку: каждый слог открывает рот и встряхивает плечи; щёки поднимают нижние веки, голова покачивается."""
    for sc, t0, f, a, b, w, st in cues.LAUGH:
        if sc != scene or w != who or not t0 - .3 < t < t0 + b - a + .9: continue
        S_, L, q = STYLE[st], b - a, t - t0; m = (ease(q, -.25 if st != 'gasp' else -.06, .12) * (1 - ease(q, L - .1, L + .85))) * k; v = env(f, a + q) if 0 <= q <= L else 0.; vs = sum(env(f, a + clamp(q + d, 0, L)) for d in (-.12, -.06, 0, .06, .12)) / 5 * (1 - ease(q, L, L + .3))
        F = mix_face(A.face, FACES[S_['face']], m); o = FACES[S_['face']]['open']; F['open'] = lerp(mix_face(A.face, A.face, 0)['open'], o * clamp(S_['base'] + v * .95, 0, 1.12), m); F['lid'] -= .1 * vs * m * (st != 'gasp'); F['lidR'] -= .07 * vs * m * (st != 'gasp'); F['cheek'] += .18 * vs * m; F['w'] += .05 * v * m; A.face = F
        lag = env(f, a + clamp(q - .05, 0, L)) * (q < L + .05); A.shrug += (.012 + S_['sh'] * lag) * m; A.head[0] += S_['back'] * m * (.6 + .4 * vs) - .05 * lag * m; A.head[1] += S_['roll'] * m * math.sin(q * 3.1 + .6); A.spine[0] += (-S_['bend'] * .8 + .045 * lag) * m; A.spine[2] += .03 * m * math.sin(q * 4.3); A.breath = 1 + m
    return A
def nod(A, t, *at, k=.09):
    """Кивки слушающего: короткий вниз — мягкий возврат."""
    for a in at: q = t - a; A.head[0] -= k * (pulse(q, 0, .42, .16) + .5 * pulse(q, .4, .78, .16))
class Wet:
    """Намокание: ткань и волосы темнеют и блестят, на лице и плечах появляются капли."""
    def __init__(s, A, n=24, seed=5):
        s.nodes = []; mats = {m for o in A.sets[A.outfit] for m in o.data.materials if m} | {A.hairmat}
        for m in mats:
            nt = m.node_tree; bs = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
            if not bs: continue
            i = bs.inputs['Base Color']; h = nt.nodes.new('ShaderNodeHueSaturation')
            if i.links: src = i.links[0].from_socket; nt.links.new(src, h.inputs['Color'])
            else: h.inputs['Color'].default_value = i.default_value
            nt.links.new(h.outputs[0], i); r = bs.inputs['Roughness']; s.nodes.append((h, r, r.default_value, bool(r.links)))
        r = random.Random(seed); s.d = []; w = water(0xd8eef8, .02)
        for i in range(n):
            q = r.uniform(.007, .014)
            if i < n * .6: x, z = r.uniform(-.19, .19), r.uniform(-.3, .2); y = float(A.front(x, z)) + .002; bone, p = 'head', (x, y, A.headC + z)
            else: x, z = r.uniform(-.24, .24), r.uniform(.25, .85); bone, p = 'chest', (x, A._chest_y(x, z) + .035, z)
            o = A.attach(Build().add(g_ball(1, 10), w, S(q, q * .7, q * 1.25)).obj('wetdrop'), bone); o.location = p; s.d.append((o, V(p), r.random(), r.uniform(.0, .05)))
        s.drip = A.attach(Build().add(g_lathe([(0, -.03), (.017, -.012), (.017, .006), (.006, .026), (0, .034)], 12), w).obj('nosedrop'), 'head')
    def at(s, k, t=0., drops=1.):
        for h, r, r0, lk in s.nodes:
            h.inputs['Value'].default_value = 1 - .42 * k; h.inputs['Saturation'].default_value = 1 + .15 * k
            if not lk: r.default_value = lerp(r0, .32, k)
        for o, p, ph, sp in s.d: show(o, k > .05 and ph < drops); o.location = p - V((0, 0, ((t * sp + ph * .1) % .1)))
        show(s.drip, False)
def grip(A, n, p, d, palm=None, c=.8, k=1., base=None):
    """Рука берёт предмет в точке p; d — направление пальцев."""
    A.reach(n, p, k, d, palm, c, base)
def lp(a, b, k): return V(a).lerp(V(b), clamp(k))
def mat(x, y, z, p):
    """Матрица из осей и точки."""
    m = Matrix.Identity(4)
    for i, a in enumerate((V(x), V(y), V(z))):
        for j in range(3): m[j][i] = a[j]
    m.translation = V(p); return m
def put(o, m): o.rotation_mode = 'QUATERNION'; o.matrix_world = m
class Scene:
    extras = True              # второстепенные персонажи считаются только в итоговом проходе
    def pose(s, t, dt=1 / FPS, r=3):
        """Кадр без рывков и без зависимости от порядка рендера: взгляды сходятся за два прохода,
        поворот кистей усредняется по соседним кадрам внутри одного плана."""
        who = [a for q, a in vars(s).items() if hasattr(a, 'hdir') and q not in getattr(s, 'names', ())]
        for a in who: a.hq = a.lag = None
        s.extras = False; s.at(t); s.at(t); sh = s.c.shot; hd = {id(a): [(0, a.hdrec.copy())] for a in who}; mid = [dict(a.hrec) for a in who]; acc = [{n: q * 1. for n, q in m.items()} for m in mid]
        for k in range(1, r + 1):
            for sg in (-1, 1):
                if t + sg * k * dt < 0: continue
                s.at(t + sg * k * dt)
                if s.c.shot != sh: continue
                w = math.exp(-(k / 1.6) ** 2)
                for a in who:
                    if sg < 0: hd[id(a)].append((k, a.hdrec.copy()))
                for a, m, c in zip(who, mid, acc):
                    for n, q in a.hrec.items(): c[n] = c[n] + q * (w if q.dot(m[n]) >= 0 else -w)
        for a, c in zip(who, acc): a.hq = {n: q.normalized() for n, q in c.items()}
        for a in who:
            h = hd[id(a)]; H = h[0][1]; g = V()
            for k, M in h[1:]: d = (H.to_quaternion().inverted() @ M.to_quaternion()); d = d if d.w > 0 else -d; ax = V((d.x, d.y, d.z)) * 2 / k; u = H.to_3x3().inverted() @ (M.translation - H.translation) / k; g += (ax * 2.4 + V((u.z * -1.2 + u.y * .9, -u.x * 1.1, 0))) / max(1, len(h) - 1)
            a.lag = g
        s.extras = True; s.at(t); s.at(t)
        for a in who: a.hq = a.lag = None
    def cam(s, t, shots, **kw): s.c.shots(t, shots, **kw)
    @staticmethod
    def cut(t, *c): """Номер плана по списку времён склеек."""; return sum(t >= x for x in c)
