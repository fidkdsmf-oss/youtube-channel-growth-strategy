"""Ядро: математика, ключевые кадры, геометрия со скруглёнными рёбрами, материалы, физика падений, камера."""
import math, random, os, hashlib
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

FPS = 24
CACHE = dict(key=None, n=0); CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out', 'cache')
V = Vector
pi = math.pi
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
FONT_X = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'

# ---------------------------------------------------------------- время
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def lerp(a, b, k):
    if isinstance(a, (tuple, list)): return tuple(lerp(x, y, k) for x, y in zip(a, b))
    return a + (b - a) * k
def smooth(k): k = clamp(k); return k * k * k * (k * (6 * k - 15) + 10)
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= b)
def ease(t, a, b): return smooth(seg(t, a, b))
def pulse(t, a, b, f=.25): return ease(t, a, a + f) * (1 - ease(t, b - f, b))
def kf(t, *keys):
    """Ключевые кадры (время, значение) с плавным входом и выходом."""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1: return lerp(v0, v1, smooth((t - t0) / (t1 - t0)) if t1 > t0 else 1)
    return keys[-1][1]
def wob(t, seed=0., f=1.):
    """Плавный псевдошум −1…1 для микродвижений."""
    return (math.sin(t * f * 1.7 + seed * 3.1) + math.sin(t * f * 2.9 + seed * 7.7) * .6 + math.sin(t * f * .83 + seed * 1.3)) / 2.6

def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def R(ax, deg): return Matrix.Rotation(math.radians(deg), 4, ax)
def S(x, y=None, z=None):
    if y is None: y = z = x
    return Matrix.Diagonal((x, y, z, 1))
def frame_from(o, down, front):
    """Система координат: −Z вдоль down, +Y по возможности к front."""
    z = -V(down).normalized(); y = V(front) - z * V(front).dot(z)
    if y.length < 1e-5: y = V((0, 0, 1)).cross(z) if abs(z.z) < .9 else V((0, 1, 0)); y = y - z * y.dot(z)
    y.normalize(); x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = o
    return m

# ---------------------------------------------------------------- материалы
def rgb(h):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(((h >> s) & 255) / 255) for s in (16, 8, 0))
_mats = {}
def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes['Principled BSDF']
def paint(c, rough=.75, var=.16, scale=2.2, bump=0., kind='plain', c2=None, coat=0.):
    """«Рисованный» материал: акварельные разводы цвета + фактура (wood | cloth | knit | plaster | stone)."""
    k = ('p', c, rough, var, scale, bump, kind, c2, coat)
    if k in _mats: return _mats[k]
    m, nt, b = _new('paint'); N, L = nt.nodes, nt.links; base = np.array(rgb(c)); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .35
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .15
    if var <= 0 and not bump: b.inputs['Base Color'].default_value = (*base, 1); _mats[k] = m; return m
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 3; nz.inputs['Roughness'].default_value = .6; nz.inputs['Distortion'].default_value = .4
    if kind.startswith('wood'): mp.inputs['Scale'].default_value = {'woodx': (.25, 5, 5), 'woody': (5, .25, 5), 'woodz': (5, 5, .25)}[kind]; nz.inputs['Distortion'].default_value = 1.2
    L.new(mp.outputs[0], nz.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], r.inputs[0])
    dark = np.array(rgb(c2)) if c2 is not None else base * (1 - var * 1.6) * np.array([1.0, .96, .97 + var * .3]); light = np.minimum(1, base * (1 + var) + var * .035)
    e = r.color_ramp.elements; e[0].position = .32; e[1].position = .68; e[0].color = (*dark, 1); e[1].color = (*light, 1); r.color_ramp.elements.new(.5).color = (*base, 1)
    L.new(r.outputs[0], b.inputs['Base Color'])
    if bump:
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02; src = nz.outputs['Fac']
        if kind in ('cloth', 'knit'):
            w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 70 if kind == 'cloth' else 24; w.inputs['Distortion'].default_value = 1.5; w.inputs['Detail'].default_value = 1; w.bands_direction = 'DIAGONAL'; L.new(tc.outputs['Object'], w.inputs['Vector']); src = w.outputs['Fac']
        L.new(src, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    _mats[k] = m; return m
def wood(c=0xa8733f, ax='x', rough=.5): return paint(c, rough, .2, 3.2, .15, 'wood' + ax, coat=.12)
def cloth(c, var=.1): return paint(c, .9, var, 1.6, .1, 'cloth')
def plaster(c): return paint(c, .92, .1, .55, .12, 'plaster')
def stone(c, var=.2): return paint(c, .85, var, 1.3, .35, 'stone')
def enamel(c): return paint(c, .22, .05, 1.2, 0, coat=.5)
plastic = lambda c, rough=.6, coat=0: paint(c, rough, .08, 2., 0, coat=coat)
fabric = cloth
def metal(c=0xd8dce2, rough=.16):
    k = ('m', c, rough)
    if k not in _mats:
        m, nt, b = _new('metal')
        b.inputs['Base Color'].default_value = (*rgb(c), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = 1
        _mats[k] = m
    return _mats[k]
def glow(c, power=2.):
    k = ('g', c, power)
    if k not in _mats:
        m, nt, b = _new('glow')
        b.inputs['Base Color'].default_value = (*rgb(c), 1)
        b.inputs['Emission Color'].default_value = (*rgb(c), 1); b.inputs['Emission Strength'].default_value = power
        m.cycles.emission_sampling = 'NONE'
        _mats[k] = m
    return _mats[k]
def glass(c=0xe8f6ff, see=.88):
    """Дешёвое стекло: прозрачность + зеркальный слой без преломления."""
    k = ('gl', c, see)
    if k not in _mats:
        m, nt, b = _new('glass'); N = nt.nodes; L = nt.links
        tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*rgb(c), 1)
        gs = N.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value = .03
        mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 1 - see
        L.new(tr.outputs[0], mx.inputs[1]); L.new(gs.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
        _mats[k] = m
    return _mats[k]
def smoke():
    """Мягкий пар: сфера, прозрачная к краям. Плотность — свойство объекта (color.a)."""
    if 'smoke' not in _mats:
        m, nt, b = _new('smoke'); N = nt.nodes; L = nt.links
        tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .98, .95, 1); em.inputs[1].default_value = .8
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
        inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], inv.inputs[1])
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; L.new(inv.outputs[0], pw.inputs[0])
        oi = N.new('ShaderNodeObjectInfo'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        L.new(pw.outputs[0], mu.inputs[0]); L.new(oi.outputs['Alpha'], mu.inputs[1])
        mx = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], N['Material Output'].inputs[0]); m.cycles.emission_sampling = 'NONE'
        _mats['smoke'] = m
    return _mats['smoke']
def mirror(): return metal(0xf4f8fa, .0)
def water(c=0x9fd4ee, rough=.03):
    k = ('w', c)
    if k not in _mats:
        m, nt, b = _new('water'); b.inputs['Base Color'].default_value = (*rgb(c), 1); b.inputs['Roughness'].default_value = rough
        b.inputs['Specular IOR Level'].default_value = 1; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02
        b.inputs['Alpha'].default_value = .72
        _mats[k] = m
    return _mats[k]

# ---------------------------------------------------------------- геометрия (вершины, нормали, грани)
_geo = {}
def g_box(w, d, h, r=.04, k=2):
    key = ('b', w, d, h, r, k)
    if key in _geo: return _geo[key]
    half = np.array([w, d, h]) / 2; r = min(r, half.min() * .98)
    s = np.linspace(-1, 0, k + 1); samp = np.concatenate([s, -s[::-1]]); sgn = np.array([-1.] * (k + 1) + [1.] * (k + 1))
    n = len(samp); P, N, F = [], [], []
    for ax in range(3):
        for sd in (-1., 1.):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            A, B = np.meshgrid(np.arange(n), np.arange(n), indexing='ij')
            nn = np.zeros((n, n, 3)); nn[..., ax] = sd; nn[..., u] = np.tan(samp[A] * pi / 4); nn[..., v] = np.tan(samp[B] * pi / 4)
            nn /= np.linalg.norm(nn, axis=2, keepdims=True)
            c = np.zeros((n, n, 3)); c[..., ax] = sd * (half[ax] - r); c[..., u] = sgn[A] * (half[u] - r); c[..., v] = sgn[B] * (half[v] - r)
            base = sum(len(p) for p in P); P.append((c + nn * r).reshape(-1, 3)); N.append(nn.reshape(-1, 3))
            for i in range(n - 1):
                for j in range(n - 1):
                    q = [base + i * n + j, base + (i + 1) * n + j, base + (i + 1) * n + j + 1, base + i * n + j + 1]
                    F.append(q if sd > 0 else q[::-1])
    _geo[key] = (np.concatenate(P), np.concatenate(N), F); return _geo[key]

def g_lathe(profile, n=32, sharp=35):
    """Тело вращения вокруг Z. profile: [(r, z), ...] снизу вверх."""
    key = ('l', tuple(profile), n, sharp)
    if key in _geo: return _geo[key]
    p = np.array(profile, float); d = np.diff(p, axis=0); nr = np.stack([d[:, 1], -d[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
    runs, cur = [], [0]
    for i in range(1, len(p) - 1):
        cur.append(i)
        if nr[i - 1] @ nr[i] < math.cos(math.radians(sharp)): runs.append(cur); cur = [i]
    cur.append(len(p) - 1); runs.append(cur)
    a = np.linspace(0, 2 * pi, n, endpoint=False); ca, sa = np.cos(a), np.sin(a); P, N, F = [], [], []; base = 0
    for run in runs:
        for i in run:
            adj = [nr[j] for j in (i - 1, i) if 0 <= j < len(nr) and j >= run[0] and j < run[-1]]
            m = np.mean(adj, 0); m /= np.linalg.norm(m) + 1e-9
            P.append(np.stack([p[i, 0] * ca, p[i, 0] * sa, np.full(n, p[i, 1])], 1)); N.append(np.stack([m[0] * ca, m[0] * sa, np.full(n, m[1])], 1))
        for q in range(len(run) - 1):
            for j in range(n):
                k = (j + 1) % n; b0 = base + q * n; b1 = b0 + n
                if p[run[q], 0] < 1e-6: F.append([b0 + j, b1 + k, b1 + j])
                elif p[run[q + 1], 0] < 1e-6: F.append([b0 + j, b0 + k, b1 + j])
                else: F.append([b0 + j, b0 + k, b1 + k, b1 + j])
        base += len(run) * n
    _geo[key] = (np.concatenate(P), np.concatenate(N), F); return _geo[key]
def g_cyl(r, h, rt=None, b=.02, n=28):
    rt = r if rt is None else rt; b = min(b, h * .45, r * .9, rt * .9)
    return g_lathe([(0, 0), (r - b, 0), (r - b * .3, b * .3), (r, b), (rt, h - b), (rt - b * .3, h - b * .3), (rt - b, h), (0, h)], n)
def g_ball(r=1., n=24, e=1.):
    """Шар; e<1 — ближе к кубу (суперэллипсоид)."""
    if e == 1.: return g_lathe([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, pi, n // 2 + 1)], n)
    key = ('q', r, n, e)
    if key in _geo: return _geo[key]
    f = lambda x: np.sign(x) * np.abs(x) ** e
    m = n // 2; la = np.linspace(-pi / 2, pi / 2, m + 1); lo = np.linspace(0, 2 * pi, n, endpoint=False)
    A, B = np.meshgrid(la, lo, indexing='ij'); g = lambda x, q: np.sign(x) * np.abs(x) ** q
    P = np.stack([g(np.cos(A), e) * g(np.cos(B), e), g(np.cos(A), e) * g(np.sin(B), e), g(np.sin(A), e)], -1).reshape(-1, 3) * r
    N = np.stack([g(np.cos(A), 2 - e) * g(np.cos(B), 2 - e), g(np.cos(A), 2 - e) * g(np.sin(B), 2 - e), g(np.sin(A), 2 - e)], -1).reshape(-1, 3)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m) for j in range(n)]
    F = [[q[0], q[2], q[3]] if i < n else ([q[0], q[1], q[2]] if i >= (m - 1) * n else q) for i, q in enumerate(F)]
    _geo[key] = (P, N, F); return _geo[key]
def g_tube(pts, rad, n=12, flat=1., closed=False):
    """Трубка вдоль ломаной; rad — число или список радиусов."""
    P0 = np.array([tuple(p) for p in pts], float); m = len(P0); rad = np.full(m, rad) if np.isscalar(rad) else np.array(rad, float)
    tg = np.roll(P0, -1, 0) - np.roll(P0, 1, 0) if closed else np.gradient(P0, axis=0)
    tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
    u = np.cross(tg[0], [0, 0, 1.]); u = np.cross(tg[0], [0, 1., 0]) if np.linalg.norm(u) < .1 else u; u /= np.linalg.norm(u)
    a = np.linspace(0, 2 * pi, n, endpoint=False); P, N, F = [], [], []
    for i in range(m):
        u = u - tg[i] * (u @ tg[i]); u /= np.linalg.norm(u) + 1e-9; w = np.cross(tg[i], u)
        nn = np.outer(np.cos(a), u) + np.outer(np.sin(a), w) * flat
        P.append(P0[i] + nn * rad[i]); N.append(nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9))
    for i in range(m if closed else m - 1):
        k = (i + 1) % m
        for j in range(n): F.append([i * n + j, i * n + (j + 1) % n, k * n + (j + 1) % n, k * n + j])
    if not closed: F += [list(range(n))[::-1], [(m - 1) * n + j for j in range(n)]]
    return np.concatenate(P), np.concatenate(N), F
def g_torus(R_, r, n=36, k=10):
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    return g_tube([(R_ * math.cos(x), R_ * math.sin(x), 0) for x in a], r, k, closed=True)
def capsule(pts, r, n=12, steps=4, flat=1.):
    """Трубка с круглыми концами."""
    p = [V(x) for x in pts]; a = (p[0] - p[1]).normalized(); b = (p[-1] - p[-2]).normalized(); A, B, ra, rb = [], [], [], []
    for i in range(steps):
        q = (i + .3) / steps * pi / 2; A.append(p[0] + a * r * math.cos(q)); ra.append(r * math.sin(q)); B.insert(0, p[-1] + b * r * math.cos(q)); rb.insert(0, r * math.sin(q))
    return g_tube(A + p + B, ra + [r] * len(p) + rb, n, flat)

# ---------------------------------------------------------------- лепка: гладкое объединение объёмов (SDF) → сетка
class Clay:
    def __init__(s): s.p = []
    def cone(s, a, b, ra, rb, k=.05): s.p.append(('c', V(a), V(b), ra, rb, k)); return s
    def ell(s, c, r, k=.05, rot=None): s.p.append(('e', V(c), r, rot, 0, k)); return s
    def cut(s, c, r, k=.04): s.p.append(('x', V(c), r, None, 0, k)); return s
    def wrinkle(s, fn): s.p.append(('w', fn, 0, 0, 0, 0)); return s
    def field(s, P):
        D = np.full(len(P), 9., np.float64)
        for ty, a, b, c, d, k in s.p:
            if ty == 'c':
                a, b = np.array(a), np.array(b); ab = b - a; h = np.clip(((P - a) @ ab) / (ab @ ab + 1e-12), 0, 1); q = np.linalg.norm(P - a - h[:, None] * ab, axis=1) - (c + (d - c) * h)
            elif ty in 'ex':
                X = P - np.array(a)
                if c is not None: X = X @ np.array(c.to_3x3() if hasattr(c, 'to_3x3') else c)
                r = np.array(b if not np.isscalar(b) else (b, b, b), float); k0 = np.linalg.norm(X / r, axis=1); k1 = np.linalg.norm(X / (r * r), axis=1); q = k0 * (k0 - 1) / (k1 + 1e-9)
            else: D = D + a(P); continue
            if ty == 'x': h = np.clip(.5 - .5 * (D + q) / k, 0, 1); D = D * (1 - h) - q * h + k * h * (1 - h)
            else: h = np.clip(.5 + .5 * (D - q) / k, 0, 1); D = D * (1 - h) + q * h - k * h * (1 - h)
        return D
    def mesh(s, vox=.02, lo=None, hi=None, clip=None):
        """→ (вершины, нормали, грани); clip(P) > 0 отрезается. Результат кэшируется на диске."""
        cf = None
        if CACHE['key']:
            CACHE['n'] += 1; cf = os.path.join(CACHE_DIR, f"{CACHE['key']}_{CACHE['n']}.npz")
            if os.path.exists(cf): d = np.load(cf); return d['v'], d['N'], d['F'].tolist()
        from skimage.measure import marching_cubes
        L = [np.array(p[1]) - np.max(p[3 if p[0] == 'c' else 2]) for p in s.p if p[0] in 'ce'] + [np.array(p[2]) - p[4] for p in s.p if p[0] == 'c']; H = [np.array(p[1]) + np.max(p[3 if p[0] == 'c' else 2]) for p in s.p if p[0] in 'ce'] + [np.array(p[2]) + p[4] for p in s.p if p[0] == 'c']
        lo = np.min(L, 0) - .08 if lo is None else np.array(lo); hi = np.max(H, 0) + .08 if hi is None else np.array(hi); n = np.ceil((hi - lo) / vox).astype(int) + 1
        G = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * vox for i in range(3)], indexing='ij'), -1).reshape(-1, 3); fn = lambda P: s.field(P) if clip is None else np.maximum(s.field(P), clip(P))
        f = np.concatenate([fn(g) for g in np.array_split(G, max(1, len(G) // 200000))]).reshape(n); v, F, _, _ = marching_cubes(f, 0, spacing=(vox,) * 3); v = v + lo; e = vox * .6
        for _ in range(2):
            N = np.stack([fn(v + np.eye(3)[i] * e) - fn(v - np.eye(3)[i] * e) for i in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; v = v - N * np.clip(fn(v), -vox * .7, vox * .7)[:, None] * .9
        from scipy.spatial import cKDTree
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        pr = cKDTree(v).query_pairs(vox * .3, output_type='ndarray')        # склейка почти совпавших вершин — без «царапин» на гладкой коже
        if len(pr):
            _, lb = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (len(v), len(v))), directed=False); cnt = np.bincount(lb)[:, None]; w = np.zeros((len(cnt), 3)); np.add.at(w, lb, v); wn = np.zeros_like(w); np.add.at(wn, lb, N); v = w / cnt; N = wn / (np.linalg.norm(wn, axis=1, keepdims=True) + 1e-9); F = lb[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        F = np.array(F); a = v[F]; bad = (np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]) * N[F].sum(1)).sum(1) < 0; F[bad] = F[bad][:, ::-1]; F = F.tolist()     # все грани смотрят наружу
        if cf: os.makedirs(CACHE_DIR, exist_ok=True); np.savez(cf + f'.{os.getpid()}.npz', v=v, N=N, F=np.array(F)); os.replace(cf + f'.{os.getpid()}.npz', cf)
        return v, N, F
class Build:
    """Собирает много деталей в один объект с несколькими материалами."""
    def __init__(s): s.P, s.N, s.F, s.M, s.mats, s.n = [], [], [], [], [], 0
    def add(s, geo, mat, m=None, scale=None):
        P, N, F = geo
        if scale is not None: m = (m or Matrix()) @ S(*scale)
        if m is not None:
            A = np.array(m); P = P @ A[:3, :3].T + A[:3, 3]; N = N @ np.linalg.inv(A[:3, :3]); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
            if np.linalg.det(A[:3, :3]) < 0: F = [f[::-1] for f in F]
        if mat not in s.mats: s.mats.append(mat)
        i = s.mats.index(mat); s.P.append(P); s.N.append(N); s.F += [[v + s.n for v in f] for f in F]; s.M += [i] * len(F); s.n += len(P)
        return s
    def box(s, w, d, h, c, x=0, y=0, z=0, r=.04, m=None, k=2):
        """z — низ коробки."""
        M = T(x, y, z + h / 2) if m is None else m @ T(x, y, z + h / 2)
        return s.add(g_box(w, d, h, r, k), _m(c), M)
    def cyl(s, r, h, c, x=0, y=0, z=0, rt=None, m=None, b=.02, n=28): return s.add(g_cyl(r, h, rt, b, n), _m(c), (m or Matrix()) @ T(x, y, z))
    def ball(s, r, c, x=0, y=0, z=0, m=None, sc=(1, 1, 1), n=20): return s.add(g_ball(1., n), _m(c), (m or Matrix()) @ T(x, y, z) @ S(r * sc[0], r * sc[1], r * sc[2]))
    def tube(s, pts, r, c, m=None, n=10): return s.add(g_tube(pts, r, n), _m(c), m)
    def studs(s, x0, y0, nx, ny, z, c, step=.8, r=.24, h=.14):
        g = g_cyl(r, h, None, .025, 18)
        for i in range(nx):
            for j in range(ny): s.add(g, _m(c), T(x0 + i * step, y0 + j * step, z))
        return s
    def mesh(s, name='obj'):
        me = bpy.data.meshes.new(name)
        P = np.concatenate(s.P); me.from_pydata(P.tolist(), [], s.F)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.M); me.polygons.foreach_set('use_smooth', [True] * len(s.F))
        me.normals_split_custom_set_from_vertices(np.concatenate(s.N).tolist()); me.update()
        return me
    def obj(s, name='obj', loc=(0, 0, 0), rot=None, parent=None):
        o = bpy.data.objects.new(name, s.mesh(name)); bpy.context.scene.collection.objects.link(o)
        if parent: o.parent = parent
        o.location = loc
        if rot: o.rotation_euler = [math.radians(a) for a in rot]
        return o
def _m(c): return paint(c) if isinstance(c, int) else c
def empty(name='empty', loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc; o.parent = parent; return o
def show(o, vis):
    for x in [o, *o.children_recursive]: x.hide_render = not vis; x.hide_viewport = not vis

def text(s, size, c, loc, rot=(90, 0, 0), depth=.02, align='CENTER', font=FONT, parent=None):
    cu = bpy.data.curves.new('text', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth; cu.align_x = align; cu.align_y = 'CENTER'
    cu.font = bpy.data.fonts.load(font, check_existing=True); cu.materials.append(_m(c)); cu.resolution_u = 4
    o = bpy.data.objects.new('text', cu); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.parent = parent
    return o

def brick_wall(x0, x1, height, colors, holes=(), bw=1.6, bh=.6, d=.4, seed=3, gap=.022, r=.035):
    """Стена вдоль X (лицо смотрит в −Y, плоскость лица y=0). holes: (x0, x1, z0, z1)."""
    b = Build(); rnd = random.Random(seed)
    for row in range(round(height / bh)):
        z0, x = row * bh, x0 - (bw / 2 if row % 2 else 0)
        while x < x1 - 1e-6:
            parts = [(max(x, x0), min(x + bw, x1))]; x += bw
            for hx0, hx1, hz0, hz1 in holes:
                if z0 + bh <= hz0 + .01 or z0 >= hz1 - .01: continue
                parts = [q for a, e in parts for q in (((a, e),) if e <= hx0 or a >= hx1 else tuple(z for z in ((a, hx0) if a < hx0 else None, (hx1, e) if e > hx1 else None) if z))]
            for a, e in parts:
                if e - a > .06: b.box(round(e - a - gap, 4), d, bh - gap, rnd.choice(colors), (a + e) / 2, d / 2, z0, r, k=1)
    return b
def plank_floor(x0, x1, y0, y1, colors, w=.8, L=3.2, seed=5, h=.3, stud=False):
    b = Build(); rnd = random.Random(seed); i = 0; x = x0
    while x < x1 - 1e-6:
        y = y0 - rnd.random() * L
        while y < y1 - 1e-6:
            a, e = max(y, y0), min(y + L, y1); y += L
            if e - a > .05: b.box(w - .008, round(e - a - .01, 3), h, rnd.choice(colors), x + w / 2, (a + e) / 2, -h, .02, k=1)
        x += w; i += 1
    b.box(x1 - x0, y1 - y0, .1, 0x3a2416, (x0 + x1) / 2, (y0 + y1) / 2, -h * .6)
    return b

# ---------------------------------------------------------------- физика твёрдых тел (падение, отскок, качение до покоя)
class Fall:
    """Предрасчёт траектории: гравитация, отскоки, трение, укладывание в устойчивую ориентацию."""
    G = 22.
    def __init__(s, p, v, spin, rest_h=.05, rest_rot=(0, 0, 0), rot0=(0, 0, 0), floor=0., bounce=.38, dur=5., wall=None):
        p, v = V(p), V(v); w = V(spin); q = Euler([math.radians(a) for a in rot0]).to_quaternion(); qr = Euler([math.radians(a) for a in rest_rot]).to_quaternion()
        s.tab = []; dt = 1 / 240; hits = 0; s.hits = []
        for i in range(int(dur / dt)):
            if i % 4 == 0: s.tab.append((p.copy(), q.copy()))
            v.z -= s.G * dt; p += v * dt
            if w.length > 1e-4: q = Quaternion(w.normalized(), w.length * dt) @ q
            if p.z < floor + rest_h:
                p.z = floor + rest_h
                if v.z < -.6: s.hits.append(i * dt); v.z *= -bounce; v.x *= .7; v.y *= .7; w *= .55; hits += 1
                else: v.z = 0; f = math.exp(-dt * 7); v.x *= f; v.y *= f; w *= math.exp(-dt * 12); q = q.slerp(qr, 1 - math.exp(-dt * 11))
                if hits: q = q.slerp(qr, min(.03 * hits, .12))
            if wall and p.x > wall: p.x = wall; v.x *= -.3
    def at(s, t):
        i = clamp(t * 60, 0, len(s.tab) - 1.001); a = int(i); k = i - a
        return s.tab[a][0].lerp(s.tab[a + 1][0], k), s.tab[a][1].slerp(s.tab[a + 1][1], k)
    def put(s, o, t):
        p, q = s.at(t); o.rotation_mode = 'QUATERNION'; o.location = p; o.rotation_quaternion = q
class Drops:
    """Капли: баллистика с исчезновением на поверхности."""
    def __init__(s, n, mat, r=(.02, .05), seed=1):
        rnd = random.Random(seed); s.o = []; s.p = []
        for i in range(n):
            q = rnd.uniform(*r); s.o.append(Build().add(g_ball(1, 10), mat, S(q)).obj('drop')); show(s.o[-1], False); s.p.append((rnd.random(), rnd.random(), rnd.random(), rnd.random()))
    def burst(s, t, origin, speed, up, spread=2 * pi, ang=0., floor=0., life=1.4, sy=1.):
        for o, (a, b, c, d) in zip(s.o, s.p):
            q = t - d * .07; vz = up * (.35 + .65 * c); z = origin[2] + vz * q - 11 * q * q; vis = 0 < q < life and z > floor + .01; show(o, vis)
            if vis:
                an = ang + (a - .5) * spread; r = speed * (.25 + .75 * b) * q; o.location = (origin[0] + math.cos(an) * r, origin[1] + math.sin(an) * r * sy, z)
                st = clamp(abs(vz - 22 * q) * .05); o.scale = (1 - st * .3, 1 - st * .3, 1 + st)
    def off(s):
        for o in s.o: show(o, False)
class Steam:
    def __init__(s, n=8, size=.25, seed=2):
        rnd = random.Random(seed); s.o = [Build().add(g_ball(1, 20), smoke()).obj('steam') for _ in range(n)]; s.p = [(rnd.random(), rnd.random()) for _ in range(n)]; s.size = size
        for o in s.o: o.visible_shadow = False; o.visible_glossy = False; o.visible_diffuse = False; show(o, False)
    def at(s, t, src, height=1., amount=1., speed=.5, drift=(0, 0)):
        for i, (o, (a, b)) in enumerate(zip(s.o, s.p)):
            q = (t * speed + i / len(s.o)) % 1; al = math.sin(q * pi) ** 1.3 * .34 * amount; show(o, al > .01)
            o.location = (src[0] + math.sin(q * 6 + a * 6) * .1 * (1 + q) * height + drift[0] * q, src[1] + math.cos(q * 5 + b * 6) * .06 + drift[1] * q, src[2] + q * height)
            o.scale = [s.size * (.4 + q * 1.1)] * 3; o.scale[2] *= 1.5; o.color = (1, 1, 1, al)

# ---------------------------------------------------------------- свет, камера, рендер
def sun(c, power, direction, soft=2.):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = rgb(c); l.angle = math.radians(soft)
    o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = V(direction).to_track_quat('-Z', 'Y').to_euler(); return o
def area(c, power, loc, target, size=2., sy=None):
    l = bpy.data.lights.new('area', 'AREA'); l.energy = power; l.color = rgb(c); l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('area', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False; return o
def point(c, power, loc, r=.15):
    l = bpy.data.lights.new('pt', 'POINT'); l.energy = power; l.color = rgb(c); l.shadow_soft_size = r
    o = bpy.data.objects.new('pt', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.visible_camera = False; return o
class World:
    """Градиентное небо: низ → верх."""
    def __init__(s, low, high, power=1.):
        w = bpy.data.worlds.new('world'); bpy.context.scene.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links
        tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); s.r = N.new('ShaderNodeValToRGB'); s.bg = N['Background']
        L.new(tc.outputs['Generated'], sp.inputs[0]); L.new(sp.outputs['Z'], s.r.inputs[0]); L.new(s.r.outputs[0], s.bg.inputs[0])
        s.r.color_ramp.elements[0].position = 0.; s.r.color_ramp.elements[1].position = .55; s.set(low, high, power)
        w.cycles.sampling_method = 'NONE' if False else 'AUTOMATIC'
    def set(s, low, high, power=1.):
        e = s.r.color_ramp.elements
        for i, c in enumerate((low, high)): e[i].color = (*(rgb(c) if isinstance(c, int) else c), 1)
        s.bg.inputs[1].default_value = power

NEAR = []                       # мелочи, которые прячутся у самого объектива
class Cam:
    def __init__(s):
        c = bpy.data.cameras.new('cam'); s.d = c; s.o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(s.o); bpy.context.scene.camera = s.o
        c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.dof.use_dof = True; c.dof.aperture_blades = 0; c.clip_end = 400; s.fill = area(0xffeedd, 0, (0, 0, 0), (0, 0, 1), 1.6); s.fill.visible_glossy = False; s.fk = 2.2
    def set(s, pos, tgt, lens=50, f=1., focus=None, t=0., shake=.0, hand=.012, roll=0.):
        pos, tgt = V(pos), V(tgt); n = V((wob(t, 1, .9), wob(t, 2, .8), wob(t, 3, .7))) * hand
        if shake: n += V((math.sin(t * 83), math.sin(t * 71 + 1), math.sin(t * 97 + 2))) * shake
        p, g = pos + n, tgt + n * .6; q = (g - p).to_track_quat('-Z', 'Y')
        s.o.location = p; s.o.rotation_mode = 'QUATERNION'; s.o.rotation_quaternion = q @ Quaternion((0, 0, 1), roll)
        for o in NEAR:
            if not o.hide_render and (o.location - p).length < 2.6: show(o, False)
        fd = ((V(focus) if focus is not None else tgt) - p).length; s.fill.location = p + V((0, 0, .9)); s.fill.rotation_euler = (tgt - s.fill.location).to_track_quat('-Z', 'Y').to_euler(); s.fill.data.energy = min(70, s.fk * fd * fd)
        s.d.lens = lens; s.d.dof.focus_distance = max(.2, ((V(focus) if focus is not None else tgt) - p).length); s.d.dof.aperture_fstop = f * .085   # 1 ед. ≈ 0,4 м
    def shots(s, t, shots, **kw):
        """shots: [(начало, [(t, pos, tgt, lens), ...], {опции})]"""
        cur = [x for x in shots if t >= x[0] - 1e-6][-1]; s.shot = cur[0]; o = {**(cur[2] if len(cur) > 2 else {}), **kw}
        foc = o.pop('focus', None); foc = foc(t) if callable(foc) else foc
        s.set(kf(t, *[(k[0], tuple(k[1])) for k in cur[1]]), kf(t, *[(k[0], tuple(k[2])) for k in cur[1]]), kf(t, *[(k[0], k[3]) for k in cur[1]]), t=t, focus=foc, **o)

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); _mats.clear(); NEAR.clear()
def fast_gi(dist=4., f=1.):
    """Быстрый рассеянный свет от неба вместо второго отскока — улица считается в полтора раза быстрее."""
    s = bpy.context.scene; c = s.cycles; c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces_render = 1; s.world.light_settings.ao_factor = f; s.world.light_settings.distance = dist
def setup_render(w, h, samples):
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; r.resolution_x = w; r.resolution_y = h; r.fps = FPS; r.use_persistent_data = True
    c = s.cycles; c.samples = samples; c.use_adaptive_sampling = False; c.adaptive_threshold = .06; c.adaptive_min_samples = 4
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_quality = 'BALANCED'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 12; c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.blur_glossy = 1.; c.use_light_tree = False; c.seed = 7
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .6
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96
