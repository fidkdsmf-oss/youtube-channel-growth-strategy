"""Сказочные персонажи: цельная гладкая сетка на скелете с IK, пальцы, объёмная мимика, волосы-пряди, одежда."""
import random, hashlib
from .core import *
from .core import _m

THIGH, SHIN, ANKLE = .90, .87, .17
HIP = THIGH + SHIN + ANKLE + .01
UARM, FARM = .62, .56
WAIST, SHOULDER, NECK = .22, (.40, .84), 1.0
LEGX, SPREAD = .15, math.radians(25)
FX = (-.066, -.022, .022, .066)

EXPR = dict(lid=1., lidR=None, low=0., brow=0., browR=None, ang=0., w=1., open=0., smile=0., rnd=0., teeth=.0, skew=0., blush=0., gx=0., gz=0., puff=0., cheek=0.)
def E(**k): return {**EXPR, **k}
FACES = {
    'neutral': E(), 'sleep': E(lid=0, brow=-.1, smile=.1, w=.7), 'oneeye': E(lid=.42, lidR=0, brow=.2, browR=-.7, ang=-.2, smile=-.4, w=.9, skew=.35, low=.3),
    'groggy': E(lid=.42, brow=-.1, ang=.4, smile=-.35, w=.85), 'pain': E(lid=0, brow=-.6, ang=-.7, smile=-.3, w=1.15, open=.38, teeth=1, low=.6),
    'surprise': E(lid=1.18, brow=1., ang=.2, rnd=.75, open=.62, w=.8), 'annoyed': E(lid=.55, brow=-.65, ang=-.85, smile=-.65, w=.9, low=.35),
    'sad': E(lid=.7, brow=.15, ang=.95, smile=-.7, w=.85), 'defeat': E(lid=.0, brow=-.3, ang=.8, smile=-.55, w=.8), 'sigh': E(lid=.3, brow=.1, ang=.8, rnd=.6, open=.25, w=.7, puff=.6),
    'effort': E(lid=.6, brow=-.3, ang=-.3, smile=-.15, w=.7, skew=.4), 'brush': E(lid=.6, brow=.1, ang=.2, w=1.05, open=.3, teeth=1, smile=.1),
    'interest': E(lid=1.05, brow=.5, ang=.15, w=.6, open=.12, rnd=.3), 'awe': E(lid=1.12, brow=.75, ang=.45, w=.62, open=.3, rnd=.5, blush=.5, smile=.2),
    'love': E(lid=.86, brow=.45, ang=.45, smile=.78, w=1.05, blush=1., low=.3, cheek=.2), 'smile': E(lid=.93, brow=.25, smile=.78, w=1.07, low=.25, blush=.3, cheek=.15),
    'grin': E(lid=.82, brow=.4, smile=.95, w=1.2, open=.38, teeth=1, low=.5, blush=.5, cheek=.35), 'laugh': E(lid=.34, brow=.55, ang=.2, smile=1., w=1.22, open=.7, teeth=1, low=.95, blush=.7, cheek=.8),
    'laughM': E(lid=.3, brow=.45, ang=.05, smile=1., w=1.26, open=.8, teeth=1, low=.95, blush=.55, cheek=.9), 'laughF': E(lid=.38, brow=.6, ang=.3, smile=1., w=1.12, open=.75, teeth=1, low=.9, blush=.9, cheek=.8),
    'giggle': E(lid=.6, brow=.6, ang=.5, smile=.95, w=1.0, open=.28, teeth=.9, low=.8, blush=1., cheek=.6), 'chuckle': E(lid=.62, brow=.35, ang=.1, smile=.95, w=1.14, open=.2, teeth=.9, low=.75, blush=.4, cheek=.65), 'gasp': E(lid=1.22, brow=1.05, ang=.45, rnd=.6, open=.7, w=.82, blush=.4),
    'shy': E(lid=.75, brow=.35, ang=.8, smile=.5, w=.75, blush=1., gx=.5, gz=-.5), 'panic': E(lid=1.2, brow=1., ang=.7, w=1.2, open=.5, teeth=1, smile=-.35, blush=.6),
    'cool': E(lid=.62, brow=.1, browR=.9, smile=.6, w=.9, skew=.5, blush=.5), 'content': E(lid=.0, brow=.3, ang=.3, smile=.85, w=1.05, blush=.8), 'tired': E(lid=.55, brow=-.05, ang=.65, smile=-.4, w=.8),
}
def mix_face(a, b, k):
    a, b = dict(a), dict(b)
    for d in (a, b):
        if d['lidR'] is None: d['lidR'] = d['lid']
        if d['browR'] is None: d['browR'] = d['brow']
    return {n: lerp(a[n], b[n], k) for n in a}
def faces(t, *keys, trans=.3):
    """keys: (время начала, имя). Выражения плавно перетекают."""
    cur = FACES[keys[0][1]] if isinstance(keys[0][1], str) else keys[0][1]; out = mix_face(cur, cur, 0)
    for a, n in keys[1:]:
        if t > a: out = mix_face(out, FACES[n] if isinstance(n, str) else n, ease(t, a, a + trans))
    return out
def ik(a, c, l1, l2, pole):
    d = c - a; L = min(d.length, (l1 + l2) * .9995); L = max(L, abs(l1 - l2) + .02); u = d.normalized(); c = a + u * L
    p = pole - u * pole.dot(u); p = p.normalized() if p.length > 1e-4 else V((0, 0, 1))
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); return a + u * x + p * h, c

LOOKS = {
    'hero': dict(skin=0xebb18c, hair=0x3a2216, brow=0x2c190f, iris=0x6b4424, style='quiff', shoe=0x1f1c1e, outfits=('home', 'suit'), shirt=0xf7f4ee, legs=0x3c475c, suit=0x252a38, tie=0x1f222c, office=True, eye=.93),
    'girl': dict(skin=0xf0bf9d, hair=0x5a321c, brow=0x4a2917, iris=0x6f8a4a, style='waves', shoe=0x6b4030, outfits=('dress', 'home'), legs=0xd99ab0, shirt=0xcfe0ee, skirt=0xd98d90, belt=0x6b4030, slim=True, lashes=True, office=True, eye=1.06),
    'barista': dict(skin=0xb77c55, hair=0x1f1511, brow=0x1f1511, iris=0x4a2c18, style='quiff', puff=.13, shoe=0x2a1e18, outfits=('suit',), suit=0x4a3a30, shirt=0xf3eadb, apron=0x4f7d63, mustache=True, office=True, eye=.92),
    'p1': dict(skin=0xd99a6c, hair=0x2a1b12, brow=0x2a1b12, iris=0x4a3020, style='quiff', puff=.1, shoe=0x3a2618, outfits=('suit',), suit=0x5b4a3c, shirt=0x9db592, tie=0xb98a3c, office=True, eye=.92),
    'p2': dict(skin=0xf0c09a, hair=0xb98a48, brow=0x8a6430, iris=0x4a6a86, style='waves', shoe=0x5a3826, outfits=('dress',), shirt=0xf6ead2, skirt=0xcf9a3f, belt=0x5a3826, slim=True, lashes=True, office=True, eye=1.0),
    'p4': dict(skin=0xf2c3a2, hair=0x8f4322, brow=0x6b3418, iris=0x5a7f5a, style='waves', shoe=0x4a3026, outfits=('dress',), shirt=0xf3e8d6, skirt=0x5f8f7a, belt=0x4a3026, slim=True, lashes=True, office=True, eye=1.0),
    'p5': dict(skin=0xe6b08a, hair=0x9c968e, brow=0x7f7870, iris=0x4f6f8a, style='quiff', puff=.06, shoe=0x33261e, outfits=('suit',), suit=0x7a5644, shirt=0xeadfca, tie=0x4f6f62, mustache=True, office=True, eye=.9),
    'p6': dict(skin=0x9a6644, hair=0x1b120e, brow=0x1b120e, iris=0x3a2416, style='waves', shoe=0x5a3826, outfits=('dress',), shirt=0xecc05a, skirt=0x5d6494, belt=0x3a2a20, slim=True, lashes=True, office=True, eye=1.02),
    'p7': dict(skin=0xe9b58e, hair=0x7a5230, brow=0x5a3a20, iris=0x4a6a50, style='quiff', puff=.09, shoe=0x5a3a28, outfits=('suit',), suit=0x5f8070, shirt=0xf1e2bd, office=True, eye=.92),
    'p3': dict(skin=0x8a5a3a, hair=0x15110e, brow=0x15110e, iris=0x332211, style='quiff', puff=.05, shoe=0x2a1e18, outfits=('suit',), suit=0x3f4a5c, shirt=0x7fa9b5, office=True, eye=.92),
}

class Actor:
    def __init__(s, look='hero', lite=False):
        s.L = LOOKS[look]; s.lite = lite; s.name = look; s.seed = sum(map(ord, look)) % 17; s.slim = s.L.get('slim'); s.k = .86 if s.slim else 1.
        s.F = {}; s.rest = {}; s.par = {}; s.locks = []; s.sets = {}; s.vx = 1.6 if lite else 1.
        CACHE.update(key=f'{look}{int(lite)}_' + hashlib.md5((open(__file__).read().split('def _ske' + 'leton')[1].split('def _fa' + 'ce(')[0] + repr(s.L)).encode()).hexdigest()[:10], n=0)
        s._skeleton(); s._head(); s._body(); CACHE['key'] = None; s._face(); s._hair(); s.reset(); s.wear(s.L['outfits'][0])

    # ------------------------------------------------ арматура (руки в позе «А», чтобы веса не путались с телом)
    @property
    def sw(s): return SHOULDER[0] * (.84 if s.slim else 1)
    def _skeleton(s):                                    # v2
        F, par = {}, {}
        def j(n, p, m): F[n] = m; par[n] = p
        j('pelvis', None, T(0, 0, HIP)); j('chest', 'pelvis', T(0, 0, HIP + WAIST)); j('head', 'chest', T(0, 0, HIP + WAIST + NECK))
        for n, sx in (('L', -1), ('R', 1)):
            A = T(sx * s.sw, 0, HIP + WAIST + SHOULDER[1]) @ Matrix.Rotation(-sx * SPREAD, 4, 'Y'); j('uarm' + n, 'chest', A); A = A @ T(0, 0, -UARM); j('farm' + n, 'uarm' + n, A); H = A @ T(0, 0, -FARM); j('hand' + n, 'farm' + n, H); j('tw' + n, 'farm' + n, A)
            for i, x in enumerate(FX): j(f'f{i}a{n}', 'hand' + n, H @ T(x, .0, s.fz(i))); j(f'f{i}b{n}', f'f{i}a{n}', H @ T(x, 0, s.fz(i) - .085))
            j('tha' + n, 'hand' + n, H @ T(-sx * .075, .03, -.05) @ Matrix.Rotation(sx * .5, 4, 'Y')); j('thb' + n, 'tha' + n, F['tha' + n] @ T(0, 0, -.08))
            h = T(sx * LEGX, 0, HIP - .01); j('thigh' + n, 'pelvis', h); j('shin' + n, 'thigh' + n, h @ T(0, 0, -THIGH)); j('foot' + n, 'shin' + n, h @ T(0, 0, -THIGH - SHIN))
        a = bpy.data.armatures.new(s.name); s.arm = bpy.data.objects.new(s.name, a); bpy.context.scene.collection.objects.link(s.arm)
        bpy.context.view_layer.objects.active = s.arm; bpy.ops.object.mode_set(mode='EDIT')
        for n, m in F.items():
            b = a.edit_bones.new(n); up = 1 if n in ('chest', 'head', 'pelvis') else -1; b.head = m.translation; b.tail = m @ V((0, 0, .1 * up))
            if par[n]: b.parent = a.edit_bones[par[n]]
        bpy.ops.object.mode_set(mode='OBJECT'); s.order = list(F); s.par = par; s.F = F; s.F0 = {n: m.copy() for n, m in F.items()}
        for n in F: s.rest[n] = a.bones[n].matrix_local.copy(); s.arm.pose.bones[n].rotation_mode = 'QUATERNION'
        s.arm.hide_render = True
    @staticmethod
    def fz(i): return (-.165, -.18, -.178, -.158)[i]
    def attach(s, o, bone):
        o.parent = s.arm; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_parent_inverse = (s.rest[bone] @ T(0, .1, 0)).inverted() @ s.F0[bone]; return o
    def part(s, bone, b, name=None): return s.attach(b.obj(name or bone), bone)
    def skin(s, geo, mat, bones, sig=.05, name='skin', bias=None):
        """Привязка сетки к костям: веса мягко делятся между ближайшими отрезками скелета."""
        o = Build().add(geo, mat).obj(name); P = geo[0]; D = []
        ends = {'pelvis': (0, 0, .2), 'chest': (0, 0, .8), 'head': (0, 0, .6), 'thigh': (0, 0, -THIGH), 'shin': (0, 0, -SHIN), 'foot': (0, .25, -.1), 'uarm': (0, 0, -UARM), 'farm': (0, 0, -FARM), 'hand': (0, 0, -.16), 'tha': (0, 0, -.08), 'thb': (0, 0, -.07)}
        for bn in bones:
            k = bn.rstrip('LR'); e = ends.get(k, (0, 0, -.085 if k.endswith('a') else -.075)); a = np.array(s.F0[bn].translation); b = np.array(s.F0[bn] @ V(e)); ab = b - a
            h = np.clip((P - a) @ ab / (ab @ ab), 0, 1); d = np.linalg.norm(P - a - h[:, None] * ab, axis=1); D.append(d + ((bias or {}).get(k, 0)) + (1.4 * np.maximum(0, d - (.135 if k == 'uarm' else .11)) if bias and k in ('uarm', 'farm') else 0))
        D = np.array(D); W = np.exp(-(D - D.min(0)) / sig); W[W < .02] = 0; W /= W.sum(0)
        if name.startswith('arm'):                       # поворот кисти плавно распределяется по предплечью
            i = next(i for i, q in enumerate(bones) if q.startswith('farm')); n_ = bones[i][-1]; a = np.array(s.F0['farm' + n_].translation); b = np.array(s.F0['hand' + n_].translation); h = np.clip(((P - a) @ (b - a) / ((b - a) @ (b - a)) - .12) / .8, 0, 1); bones = bones + ['tw' + n_]; W = np.vstack([W, W[i] * h]); W[i] *= 1 - h
        for i, bn in enumerate(bones):
            vg = o.vertex_groups.new(name=bn); q = np.round(W[i], 2)
            for w in np.unique(q[q > 0]): vg.add(np.where(q == w)[0].tolist(), float(w), 'REPLACE')
        o.parent = s.arm; m = o.modifiers.new('arm', 'ARMATURE'); m.object = s.arm; m.use_deform_preserve_volume = True
        return o
    def wear(s, name):
        """Сменить наряд (дом → костюм). Лицо, волосы и пропорции не меняются."""
        s.outfit = name
        for n, os in s.sets.items():
            for o in os: show(o, n == name)
        return s

    # ------------------------------------------------ голова: лепка черепа, щёк, носа, ушей, шеи
    def _head(s):
        L = s.L; g = s.slim; s.headC = .43; c = Clay(); C = s.headC
        q = lambda x, y, z: (x, y, z + C)
        c.ell(q(0, -.03, .09), (.305, .345, .325)); c.ell(q(0, .055, -.085 if g else -.10), (.205 if g else .25, .25 if g else .262, .235 if g else .27), .08)
        if g: c.cone(q(0, .07, -.13), q(0, .125, -.25), .185, .095, .13)      # мягкий овал лица к подбородку
        else: c.ell(q(0, .175, -.30), (.088, .085, .078) if L.get('office') else (.1, .08, .075), .1)
        for x in (-1, 1):
            c.ell(q(x * (.122 if g else .135), .185, -.09 if g else -.095), (.096 if g else .105, .104 if g else .11, .096 if g else .1), .07); c.ell(q(x * .12, .245, .13), (.12, .06, .06), .1)
            if L.get('office') and not g: c.ell(q(x * .158, .05, -.25), (.066, .11, .075), .07)
            elif not g: c.ell(q(x * .175, .03, -.23), (.06, .1, .08), .08)
            c.ell(q(x * .3, -.03, -.03), (.03, .068, .1), .025, R('Z', -x * 22)); c.cut(q(x * .335, .0, -.02), (.018, .035, .06), .02)
        c.cone(q(0, .295, .03), q(0, .35 if g else .366, -.075), .022, .031 if g else .038, .05); [c.ell(q(x * .032, .345, -.088), (.022, .03, .02), .025) for x in (-1, 1)]
        if L.get('office') and not g: c.ell(q(0, .366, -.074), (.044, .038, .038), .035)
        for x in (-1, 1): c.cut(q(x * .128, .39, .012), (.085, .07, .075), .07)
        nr = .098 if g else .125; c.cone(q(0, -.05, -.2), q(0, -.035, -.52), nr, nr * 1.05, .06); c.ell(q(0, -.03, -.62), (.2 if g else .21, .12, .12), .09)
        geo = c.mesh(.0135 * s.vx); s.hgeo = geo; W = T(0, 0, HIP + WAIST + NECK); P = geo[0]
        n = 90; xs = np.linspace(-.34, .34, n); zs = np.linspace(-.42, .46, n); X, Z = np.meshgrid(xs, zs, indexing='ij'); Y = np.full(X.shape, .47)
        for _ in range(26): Y -= np.clip(c.field(np.stack([X.ravel(), Y.ravel(), Z.ravel() + C], 1)).reshape(X.shape), -.05, .2) * .8; Y = np.maximum(Y, -.1)
        s.fy, s.fx0, s.fz0, s.fn = Y, -.34, -.42, n
        m = s.headmat(); s.skinmat = m; M = np.array(W); Pw = P + M[:3, 3]
        o = s.headobj = s.skin((Pw, geo[1], geo[2]), m, ['head', 'chest'], .05, 'head', {'head': -.0}); zz = P[:, 2] - C; w = np.clip((-.24 - zz - P[:, 1] * .35) / .2, 0, 1); w = w * w * (3 - 2 * w)
        o.vertex_groups.clear(); a, b = o.vertex_groups.new(name='head'), o.vertex_groups.new(name='chest'); qv = np.round(w, 2)
        for v in np.unique(qv): ix = np.where(qv == v)[0].tolist(); a.add(ix, 1 - float(v), 'REPLACE'); b.add(ix, float(v), 'REPLACE')
        s.H0 = Pw.copy(); x, y, z = P[:, 0], P[:, 1], zz; G = lambda cx, cy, cz, r: np.exp(-((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / (2 * r * r)); fr = 1 / (1 + np.exp(-(y - .1) / .03))
        s.wJaw = fr / (1 + np.exp((z + .225 + 0) / .022)) * np.clip((z + .5) / .1, 0, 1); s.wCheek = [G(sx * .155, .25, -.1, .06) for sx in (-1, 1)]; s.wBrow = G(-.12, .3, .15, .06) + G(.12, .3, .15, .06); s.wCorner = [G(sx * .1, .31, -.19, .04) for sx in (-1, 1)]; s.wPuff = G(-.15, .2, -.16, .06) + G(.15, .2, -.16, .06)
    def front(s, x, z):
        """Передняя поверхность лица (y) в координатах относительно центра головы."""
        x, z = np.asarray(x, float), np.asarray(z, float); u = np.clip((x + .34) / .68 * (s.fn - 1), 0, s.fn - 1.001); v = np.clip((z + .42) / .88 * (s.fn - 1), 0, s.fn - 1.001); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; Y = s.fy
        return Y[i, j] * (1 - a) * (1 - b) + Y[i + 1, j] * a * (1 - b) + Y[i, j + 1] * (1 - a) * b + Y[i + 1, j + 1] * a * b
    def headmat(s):
        """Кожа: тёплый подповерхностный оттенок, румянец щёк и носа (управляется мимикой)."""
        m = bpy.data.materials.new('skin'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; bs = N['Principled BSDF']; z0 = HIP + WAIST + NECK + s.headC
        bs.inputs['Roughness'].default_value = .5; bs.inputs['Sheen Weight'].default_value = .15; bs.inputs['Subsurface Weight'].default_value = .0
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'rest'; s.blushN = N.new('ShaderNodeValue'); acc = None
        def blob(p, r0, r1, amt):
            nonlocal acc
            d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = p; K.new(at.outputs['Vector'], d.inputs[0]); r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'
            for n, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (r0, r1, amt, 0)): r.inputs[n].default_value = v
            K.new(d.outputs['Value'], r.inputs['Value'])
            if acc is None: acc = r.outputs[0]
            else: ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; K.new(acc, ad.inputs[0]); K.new(r.outputs[0], ad.inputs[1]); acc = ad.outputs[0]
        for x in (-.16, .16): blob((x, .27, z0 - .11), .01, .13, 1.)
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; K.new(acc, mu.inputs[0]); K.new(s.blushN.outputs[0], mu.inputs[1]); acc = mu.outputs[0]
        blob((0, .39, z0 - .08), .01, .085, .22); [blob((x * .32, -.03, z0 - .03), .02, .12, .35) for x in (-1, 1)]
        mx = N.new('ShaderNodeMixRGB'); mx.inputs[1].default_value = (*rgb(s.L['skin']), 1); mx.inputs[2].default_value = (*(np.array(rgb(s.L['skin'])) * np.array([1.02, .42, .36])), 1); K.new(acc, mx.inputs[0]); K.new(mx.outputs[0], bs.inputs['Base Color'])
        return m

    # ------------------------------------------------ тело, кисти и одежда
    def _body(s):
        L, k, vx = s.L, s.k, s.vx; W = HIP + WAIST; hand = paint(L['skin'], .5, .05, 3.); F0 = s.F0; shz = SHOULDER[1]
        P0 = lambda n, x=0, y=0, z=0: tuple(F0[n] @ V((x, y, z)))
        s.common = []
        def arms(bare):
          out = []
          for n, sx in (('L', -1), ('R', 1)):                 # предплечье + кисть с пятью пальцами
              c = Clay(); f, h = 'farm' + n, 'hand' + n; r = .062 * (.86 if s.slim else 1)
              
              if bare == 2: c.cone(P0(f, 0, 0, -.06), P0(f, 0, 0, -.2), r * 1.08, r * 1.08, .03)
              elif bare: c.cone(P0('uarm' + n, 0, 0, -UARM * .4), P0(f), r * 1.15, r * 1.02, .03); c.cone(P0(f), P0(f, 0, 0, -.2), r * 1.05, r * 1.08, .03)
              c.cone(P0(f, 0, 0, -.2 if bare else -.42), P0(h, 0, 0, .02), r * (1.05 if bare else .74), r * .68, .03)
              q = .9 if s.slim else 1.; c.ell(P0(h, 0, .005, -.095), (.078 * q, .034, .09), .03, F0[h].to_3x3().transposed().to_4x4().inverted().to_3x3().transposed().to_4x4() if False else F0[h].to_3x3().inverted().transposed())
              for i in range(4): a = f'f{i}a{n}'; b = f'f{i}b{n}'; rr = (.0205, .0215, .0205, .018)[i] * q; c.cone(P0(h, FX[i] * .8, 0, -.1), P0(a), rr * 1.1, rr * 1.05, .016); c.cone(P0(a), P0(b), rr * 1.02, rr, .008); c.cone(P0(b), P0(b, 0, 0, -.062), rr, rr * .82, .008)
              c.cone(P0(h, -sx * .03, .01, -.04), P0('tha' + n), .034 * q, .029 * q, .025); c.cone(P0('tha' + n), P0('thb' + n), .026 * q, .024 * q, .012); c.cone(P0('thb' + n), P0('thb' + n, 0, 0, -.055), .0235 * q, .019 * q, .01)
              o = s.skin(c.mesh(.0095 * vx), hand, ['uarm' + n, f, h, 'tha' + n, 'thb' + n] + [f'f{i}{p}{n}' for i in range(4) for p in 'ab'], .012, 'arm' + n); out.append(o)
          return out
        # ткань: складки у локтей, талии, коленей
        joints = [np.array(F0[q].translation) for q in ('farmL', 'farmR', 'shinL', 'shinR')] + [np.array((0, .05, W + .06)), np.array((-.28, .05, W + .62)), np.array((.28, .05, W + .62))]
        def fold(amp):
            def fn(P):
                m = sum(np.exp(-((P - q) ** 2).sum(1) / (2 * .15 ** 2)) for q in joints); a_, b_ = P[:, 0], P[:, 2]
                return amp * (1.3 * m * np.sin(b_ * 27 + np.sin(a_ * 13 + 1) * 2.4 + P[:, 1] * 9) + .7 * np.sin(b_ * 7 + a_ * 11 + P[:, 1] * 6) * np.sin(a_ * 5 - b_ * 4 + 1))
            return fn
        def torso(ext, top=.0, w=1.):
            c = Clay(); w *= k; bust = .02 if s.slim else 0
            c.ell((0, 0, HIP + .06), (.30 * (1.02 if not s.slim else 1.1) * w + ext, .185 + ext, .2), .1); c.ell((0, 0, W + .16), (.235 * w * (.96 if s.slim else 1.08) + ext, .155 + ext, .24), .12); c.ell((0, .01, W + .55), (.315 * w + ext, .195 + ext + bust, .34), .12)
            for sx in (-1, 1): c.cone((sx * .08, -.02, W + shz + .035), (sx * (s.sw - .06), -.005, W + shz - .03), .088 * k + ext, .082 * k + ext, .1)
            if not s.slim: c.cone((-.05, -.07, W + shz + .035), (.05, -.07, W + shz + .035), .118 + ext, .118 + ext, .05); c.cone((0, -.075, W + shz + .0), (0, -.06, W + shz - .2), .12 + ext, .13 + ext, .06)     # ткань закрывает загривок
            if s.slim: [c.ell((sx * .11, .13, W + .5), (.1 + ext, .085 + ext, .1), .08) for sx in (-1, 1)]
            return c
        def sleeve(c, n, r0, r1, r2, ln=1., end=None):
            c.cone(P0('uarm' + n, 0, 0, -.06), P0('uarm' + n, 0, 0, -UARM * min(1, ln)), r0 * .93 * k, r1 * k, .06)
            if ln >= 1: c.cone(P0('farm' + n), P0('farm' + n, 0, 0, -FARM + (end if end is not None else .03)), r1 * k, r2 * k, .03)
        tb = ['pelvis', 'chest', 'uarmL', 'uarmR', 'farmL', 'farmR']; tbias = {'uarm': .06, 'farm': .05}
        neck = lambda P, r=.135: np.minimum(P[:, 2] - W - shz - .0, r * (1.05 if not s.slim else .95) - np.sqrt(P[:, 0] ** 2 + (P[:, 1] + .025) ** 2))
        def legs(c, r=(.155, .108, .078), hem=.1, ext=0):
            c.ell((0, 0, HIP + .05), (.292 * k * (1.02) + ext, .19 + ext, .19), .08)
            for sx in (-1, 1): h = (sx * LEGX, 0, HIP - .02); kn = (sx * LEGX, .012, HIP - THIGH); c.cone(h, kn, r[0] * k ** .5, r[1], .05); c.cone(kn, (sx * LEGX, -.01, hem + .02), r[1], r[2], .05)
            return c
        lb = ['pelvis', 'thighL', 'shinL', 'thighR', 'shinR']
        def shoe(o_c, sole, high=.0, heel=0.):
            out = []
            for n, sx in (('L', -1), ('R', 1)):
                f = 'foot' + n; c = Clay(); y0 = LEGX * sx; c.ell((y0, .2, .072), (.088 * k, .15, .062), .05); c.cone((y0, -.05, .085), (y0, .14, .08), .075 * k, .075 * k, .05); c.cone((y0, -.02, .1), (y0, -.02, .17 + high), .078 * k, .07 * k, .04)
                o = s.skin(c.mesh(.014 * vx, clip=lambda P: .02 - P[:, 2]), paint(o_c, .42, .16, 5, 0, coat=.25), [f, 'shin' + n], .03, 'shoe' + n); b = Build(); b.add(g_ball(1., 28, .8), _m(sole), T(0, .1, -ANKLE + .02) @ S(.083 * k, .238, .02)); q = s.part(f, b, 'sole'); out += [o, q]
                b = Build(); [b.tube([(-.035, .13 + i * .045, -ANKLE + .158 - i * .012), (.035, .13 + i * .045, -ANKLE + .158 - i * .012)], .008, 0xf3ead6, n=6) for i in range(3)]; out.append(s.part(f, b, 'laces'))
            return out
        for name in L['outfits']:
            O = s.sets[name] = arms(1 if name == 'home' else 2 if L.get('office') else 0)
            if name == 'home':                               # белая футболка и домашние брюки, босиком в тапочках
                c = torso(.02).ell((0, .005, HIP - .1), (.318, .228, .24), .08); [sleeve(c, n, .102, .1, 0, .5) for n in 'LR']; c.wrinkle(fold(.0045)); g = c.mesh(.018 * vx, clip=lambda P: np.maximum(HIP - .19 - P[:, 2], np.minimum(P[:, 2] - W - shz + .1 - np.clip(P[:, 1] + .02, 0, 1) * 1.9 - np.clip(-P[:, 1] - .03, 0, .16) * 1.6, .138 - np.sqrt(P[:, 0] ** 2 + (P[:, 1] + .02) ** 2)))); O.append(s.skin(g, cloth(L['shirt'], .05), tb, .05, 'tshirt', tbias))
                Q = g[0]; dq = np.hypot(Q[:, 0], Q[:, 1] + .02); near = (np.abs(dq - .145) < .022) & (Q[:, 2] > W + shz - .3); an = np.arctan2(Q[:, 1] + .02, Q[:, 0]); zz = np.array([Q[near & (np.cos(an - q) > .97), 2].max() for q in np.linspace(0, 2 * pi, 36, endpoint=False)]); zz = sum(np.roll(zz, i) for i in range(-4, 5)) / 9
                O.append(s.part('chest', Build().add(g_tube([(.147 * math.cos(q), .147 * math.sin(q) - .02, z - W + .002) for q, z in zip(np.linspace(0, 2 * pi, 36, endpoint=False), zz)], .023, 10, closed=True), cloth(0xefe8d8, .05)), 'neckline'))
                c = legs(Clay(), (.158, .118, .095), .12); c.wrinkle(fold(.006)); O.append(s.skin(c.mesh(.02 * vx, clip=lambda P: np.maximum(.13 - P[:, 2], P[:, 2] - HIP - .1)), cloth(L['legs'], .14), lb, .07, 'pants', {'shin': 0})); O += shoe(0x9fb7c4, 0xe8dcc4)
            elif L.get('office'):                            # рубашка с закатанными рукавами + галстук / фартук / юбка-миди
                sl = s.slim; white = cloth(L['shirt'], .05); c = torso(.026 if not sl else .02, w=1.06 if not sl else 1.02); nr = .15 if not sl else .128
                for n, sx in (('L', -1), ('R', 1)): c.cone(P0('uarm' + n, 0, 0, -.03), P0('uarm' + n, 0, 0, -UARM * .55), .118 * k, .112 * k, .07); c.cone(P0('uarm' + n, 0, 0, -UARM * .55), P0('farm' + n), .112 * k, .1 * k, .05); c.cone(P0('farm' + n), P0('farm' + n, 0, 0, -.13), .1 * k, .092 * k, .03)
                hem = HIP + (.1 if not sl else .16); c.wrinkle(fold(.0075)); O.append(s.skin(c.mesh(.0165 * vx, clip=lambda P: np.maximum.reduce([np.where(np.abs(P[:, 0]) < .42 * k, hem - P[:, 2], -1.), np.minimum(P[:, 2] - W - shz - np.clip(-P[:, 1] - .03, 0, .16) * .8, nr - np.sqrt(P[:, 0] ** 2 + (P[:, 1] + .025) ** 2))])), white, tb, .05, 'shirt', tbias))
                for n, sx in (('L', -1), ('R', 1)):          # отвороты рукавов
                    m_ = T(0, 0, -.13) @ R('X', 5) @ R('Y', sx * 5) @ S(k, k, 1); b = Build(); b.add(g_lathe([(.08, .06), (.1, .062), (.112, .045), (.113, .0), (.11, -.05), (.1, -.062), (.07, -.055)], 32), white, m_); b.add(g_torus(.112, .006, 36, 6), white, m_ @ T(0, 0, .015)); O.append(s.part('farm' + n, b, 'cuff'))
                kc = 1. if not sl else .8; b = Build(); col = cloth(L['shirt'], .04); b.add(g_lathe([(.168, -.08), (.158, -.03), (.147, .085), (.13, .09), (.134, 0), (.152, -.08)], 36), col, T(0, -.035, shz + .085 - .03 * bool(sl)) @ R('X', 9) @ S(kc, kc, 1 if not sl else .62))
                for sx in (-1, 1): b.add(g_box(.135 * kc, .02, .095, .008, 2), col, T(sx * .072 * kc, .128 * kc + .004, shz + .08 - .05 * bool(sl)) @ R('Z', -sx * 24) @ R('Y', sx * 34) @ R('X', 18))
                fr_ = lambda z: s._chest_y(0, z) + (.02 if not sl else .018 + .02 * math.exp(-((z - .5) / .12) ** 2)); yf = lambda z: float(np.interp(z, [0, .15, .35, .55, .7, .875], [.148, .178, .208, .225, .208, .152]))
                if L.get('tie') and not L.get('apron'):
                    tie = paint(L['tie'], .45, .14, 9.); b.add(g_ball(1., 18, .8), tie, T(0, .155, shz + .055) @ S(.04, .032, .04)); b.add(g_tube([(math.sin(z * 9) * .004, yf(z) + .022, z) for z in np.linspace(shz + .035, .0, 13)], [.03 + .032 * q for q in np.linspace(0, 1, 12)] + [.012], 14, .22), tie)
                elif not sl: b.add(g_ball(1., 18, .8), white, T(0, .1 * kc, shz + .02) @ S(.1 * kc, .055, .1))
                if not L.get('tie') and not L.get('apron'): [b.cyl(.013, .012, paint(0xf7efe0, .3, 0, coat=.5), 0, 0, 0, m=T(0, fr_(z) + .004, z) @ R('X', -90)) for z in (.06, .2, .34, .48, .62)]
                if not sl and not L.get('apron'): b.add(g_box(.105, .008, .11, .006, 2), white, T(-.17, s._chest_y(.17, .56) + .022, .53) @ R('Z', 14) @ R('X', 2))
                O.append(s.part('chest', b, 'collar')); b = Build(); lea = paint(L.get('belt', 0x2a1a12), .35, .2, 7., 0, coat=.3); br = metal(0xc9a45a, .25)
                if sl: b.add(g_torus(1., .13, 48, 10), lea, T(0, 0, .165) @ S(.243, .176, .3)); by, bz = .2, .165
                else: b.add(g_torus(1., .13, 48, 10), lea, T(0, 0, .085) @ S(.292, .197, .3)); by, bz = .228, .085
                for w_, h_, x_, z_ in ((.1, .016, 0, .036), (.1, .016, 0, -.036), (.016, .085, -.046, 0), (.016, .085, .046, 0), (.05, .012, .02, 0)): b.add(g_box(w_, .02, h_, .005, 2), br, T(x_, by, bz + z_))
                if L.get('apron'): b = Build(); b.add(g_torus(1., .13, 48, 10), cloth(L['apron'], .14), T(0, 0, .15) @ S(.305, .222, .4))
                O.append(s.part('pelvis', b, 'belt'))
                if L.get('apron'):
                    ap = cloth(L['apron'], .14); O.append(s.skin(torso(.05, w=1.06).mesh(.02 * vx, clip=lambda P: np.maximum.reduce([HIP + .1 - P[:, 2], P[:, 2] - W - .52, .03 - P[:, 1]])), ap, tb, .07, 'apron', tbias)); b = Build()
                    [b.tube([(sx * .2, s._chest_y(.2, .5) + .045, .48), (sx * .185, .215, .66), (sx * .17, .15, .8), (sx * .165, .04, shz + .085), (sx * .15, -.08, shz + .1), (sx * .13, -.2, shz - .02), (sx * .1, -.235, .6)], .02, ap) for sx in (-1, 1)]; b.tube([(-.3, .03, .0), (-.2, -.17, .01), (.2, -.17, .01), (.3, .03, .0)], .022, ap); O.append(s.part('chest', b, 'straps'))
                    c = Clay(); c.cone((0, .0, HIP + .17), (0, .12, HIP - .75), .27, .34, .05); O.append(s.skin(c.mesh(.024 * vx, clip=lambda P: np.maximum.reduce([HIP - .72 - P[:, 2], P[:, 2] - HIP - .17, .12 - P[:, 1]])), ap, ['pelvis', 'thighL', 'thighR'], .12, 'apron2', {'pelvis': -.12}))
                if not sl: c = legs(Clay(), (.16, .112, .1), .07, .01); c.wrinkle(fold(.006)); O.append(s.skin(c.mesh(.02 * vx, clip=lambda P: np.maximum(.075 - P[:, 2], P[:, 2] - HIP - .12)), cloth(L['suit'], .13), lb, .07, 'pants')); O += shoe(L['shoe'], 0x141214)
                else:
                    c = Clay(); c.ell((0, 0, HIP + .05), (.292, .2, .24), .06); c.cone((0, 0, HIP - .12), (0, .01, HIP - 1.0), .25, .37, .14)
                    c.wrinkle(lambda P: np.sin(np.arctan2(P[:, 0], P[:, 1]) * 9 + np.sin(P[:, 2] * 3) * .5) * .02 * np.clip((HIP - .1 - P[:, 2]) * 1.2, 0, 1)); O.append(s.skin(c.mesh(.02 * vx, clip=lambda P: np.maximum(HIP - .95 - P[:, 2], P[:, 2] - HIP - .19)), cloth(L['skirt'], .12), lb, .16, 'skirt', {'shin': .05, 'pelvis': -.02}))
                    c = Clay(); [c.cone((sx * LEGX * .8, 0, HIP - .5), (sx * LEGX, .012, HIP - THIGH), .09, .078, .03).cone((sx * LEGX, 0, HIP - THIGH), (sx * LEGX, -.02, .5), .078, .072, .03).cone((sx * LEGX, -.02, .5), (sx * LEGX, -.02, .14), .072, .05, .03) for sx in (-1, 1)]; O.append(s.skin(c.mesh(.018 * vx, clip=lambda P: P[:, 2] - (HIP - .85)), cloth(0xe3c3a6, .05), lb, .05, 'tights')); O += shoe(L['shoe'], 0x3a2418, .1)
            elif name == 'suit':                             # рубашка, галстук, пиджак / жилет, брюки
                vest = L.get('vest'); c = torso(.012 if vest else .0, w=1. if vest else .97); [sleeve(c, n, .092, .078, .062, 1., .0) if vest else c.cone(P0('farm' + n, 0, 0, -FARM * .7), P0('farm' + n, 0, 0, -FARM), .066 * k, .062 * k, .01) for n in 'LR']; c.wrinkle(fold(.003)); O.append(s.skin(c.mesh(.019 * vx, clip=lambda P: np.maximum.reduce([np.where(np.abs(P[:, 0]) < .47, HIP - P[:, 2], -1.), neck(P, .12), np.full(len(P), -1.) if vest else np.where((P[:, 2] > W - .02) | (np.abs(P[:, 0]) < .47), np.maximum(np.abs(P[:, 0]) - .19 - np.clip((P[:, 2] - W - .4) * .6, 0, .085) * (P[:, 1] > .02), -.03 - P[:, 1] - np.clip(P[:, 2] - W - shz + .06, 0, 1) * 9), -1.)])), cloth(L['shirt'], .05), tb, .05, 'shirt', tbias))
                b = Build(); col = cloth(L['shirt'], .04)
                b.add(g_lathe([(.165, -.08), (.156, -.03), (.145, .085), (.128, .09), (.132, 0), (.15, -.08)], 36), col, T(0, -.035, shz + .085) @ R('X', 9))
                for sx in (-1, 1): b.add(g_box(.13, .018, .085, .008, 2), col, T(sx * .068, .125, shz + .085) @ R('Z', -sx * 24) @ R('Y', sx * 32) @ R('X', 18))
                tie = paint(L['tie'], .5, .2, 9.); b.add(g_ball(1., 18, .8), tie, T(0, .15, shz + .06) @ S(.036, .028, .036))
                yf = lambda z: .165 + .055 * math.sin(clamp((z - .05) / .75) * pi); pts = [(math.sin(z * 9) * .004, yf(z) + .02, z) for z in np.linspace(shz + .04, .12, 12)]
                if not L.get('apron'): b.add(g_tube(pts, [.03 + .034 * q for q in np.linspace(0, 1, 11)] + [.012], 14, .22), tie)
                O.append(s.part('chest', b, 'collar'))
                c = torso(.034, w=1.02); jl = HIP - (.16 if not vest else -.02)
                if not vest:
                    [sleeve(c, n, .112, .098, .082, 1., .055) for n in 'LR']; c.ell((0, 0, HIP - .08), (.315, .21, .2), .12)
                    c.wrinkle(fold(.0055))
                    op = lambda P: np.where((P[:, 1] > .02), (.012 + np.clip((P[:, 2] - W - .16) * .27, 0, .3) + np.clip((W - .02 - P[:, 2]) * .22, 0, .1)) - np.abs(P[:, 0] + .0), -1.)
                    jm = cloth(L['suit'], .13); g = c.mesh(.0165 * vx, clip=lambda P: np.maximum.reduce([jl - P[:, 2], op(P), np.minimum(P[:, 2] - W - shz - np.clip(-P[:, 1] - .03, 0, .16) * .8, .1575 - np.sqrt(P[:, 0] ** 2 + (P[:, 1] + .025) ** 2))])); O.append(s.skin(g, jm, tb, .05, 'jacket', tbias)); b = Build(); lp = cloth(int(L['suit']) - 0x0a0a0a, .1)
                    for sx in (-1, 1):                       # лацканы
                        z = np.linspace(shz + .1, .17, 9); edge = [.012 + clamp((q - .16) * .27, 0, .3) for q in z]; ys = [s._chest_y(sx * (e + .03), q) + .045 for e, q in zip(edge, z)]; wd = [.03, .05, .07, .083, .088, .08, .062, .04, .012]
                        V_, F_ = [], []
                        for e, q, y, w_ in zip(edge, z, ys, wd): V_ += [(sx * (e - .004), y + .012, q), (sx * (e + w_), y + .012 - w_ * .28, q + w_ * .35), (sx * (e + w_), y - .012 - w_ * .28, q + w_ * .35), (sx * (e - .004), y - .012, q)]
                        for i in range(8): F_ += [[i * 4 + a, i * 4 + (a + 1) % 4, i * 4 + 4 + (a + 1) % 4, i * 4 + 4 + a][::sx] for a in range(4)]
                        VV = np.array(V_); b.add((VV, np.tile([0, 1., .1], (len(VV), 1)) / 1.005, F_), lp)
                    for z in (.13, .0): b.cyl(.017, .012, 0x3a2a20, .035, 0, 0, m=T(0, s._chest_y(.03, max(z, .05)) + .045, z) @ R('X', -90))
                    O.append(s.part('chest', b, 'lapels'))
                else:
                    c = Clay().ell((0, .0, HIP - .1), (.3, .2, .42), .1); O.append(s.skin(torso(.046, w=1.04).mesh(.02 * vx, clip=lambda P: np.maximum.reduce([HIP - .05 - P[:, 2], P[:, 2] - W - .52 - np.maximum(0, -P[:, 1]) * 9, .0 - P[:, 1] - .02 + np.maximum(0, P[:, 2] - W) * .0])), cloth(L.get('apron', L['suit']), .14), tb, .07, 'apron', tbias)); b = Build()
                    [b.tube([(sx * .2, s._chest_y(.2, .5) + .03, .48), (sx * .17, .16, .72), (sx * .13, .02, shz + .1), (sx * .1, -.14, shz + .06)], .016, cloth(L.get('apron', L['suit']))) for sx in (-1, 1)]; O.append(s.part('chest', b, 'straps'))
                    c = Clay(); c.cone((0, .1, HIP), (0, .12, HIP - .75), .29, .33, .05); O.append(s.skin(c.mesh(.024 * vx, clip=lambda P: np.maximum.reduce([HIP - .72 - P[:, 2], P[:, 2] - HIP - .1, .12 - P[:, 1]])), cloth(L.get('apron', L['suit']), .14), ['pelvis', 'thighL', 'thighR'], .12, 'apron2', {'pelvis': -.12}))
                c = legs(Clay(), (.152, .106, .088), .08); c.wrinkle(fold(.004)); O.append(s.skin(c.mesh(.02 * vx, clip=lambda P: np.maximum(.09 - P[:, 2], P[:, 2] - HIP - .12)), cloth(L['legs'] if vest or s.name != 'hero' else L['suit'] - 0x080808, .13), lb, .07, 'pants')); O += shoe(L['shoe'], 0x3a2a20)
            else:                                            # вязаный свитер, юбка-миди, шарф, ботиночки
                c = torso(.022); [sleeve(c, n, .1, .092, .078, 1., .02) for n in 'LR']; c.wrinkle(fold(.004)); O.append(s.skin(c.mesh(.017 * vx, clip=lambda P: np.maximum(np.where(np.abs(P[:, 0]) < .4, HIP + .14 - P[:, 2], -1.), neck(P))), paint(L['knit'], .95, .09, 2., .12, 'knit'), tb, .05, 'sweater', tbias))
                c = Clay(); c.ell((0, 0, HIP + .05), (.292, .2, .24), .06); c.cone((0, 0, HIP - .12), (0, .01, HIP - 1.06), .25, .4, .14)
                c.wrinkle(lambda P: np.sin(np.arctan2(P[:, 0], P[:, 1]) * 15) * .016 * np.clip((HIP - P[:, 2]) * 1.4, 0, 1)); g = c.mesh(.021 * vx, clip=lambda P: np.maximum(HIP - 1.03 - P[:, 2], P[:, 2] - HIP - .2)); so = s.skin(g, cloth(L['skirt'], .12), lb, .16, 'skirt', {'shin': .05, 'pelvis': -.02}); O.append(so)
                b = Build(); b.add(g_torus(.236, .034, 40, 10), cloth(0x8a5a3a), T(0, 0, .155) @ S(1, .72, 1)); O.append(s.part('pelvis', b, 'belt'))
                c = Clay(); [c.cone((sx * LEGX * .8, 0, HIP - .5), (sx * LEGX, .012, HIP - THIGH), .09, .078, .03).cone((sx * LEGX, 0, HIP - THIGH), (sx * LEGX, -.02, .5), .078, .072, .03).cone((sx * LEGX, -.02, .5), (sx * LEGX, -.02, .14), .072, .05, .03) for sx in (-1, 1)]; O.append(s.skin(c.mesh(.018 * vx, clip=lambda P: P[:, 2] - (HIP - .93)), cloth(0xe9d8c0, .05), lb, .05, 'tights'))
                sc = cloth(L['scarf'], .16); b = Build(); a = np.linspace(0, 2 * pi, 44, endpoint=False)
                for r, z, th, tl in ((.165, .87, .058, 10), (.155, .95, .05, -7)): b.add(g_tube([(r * 1.05 * math.cos(q), r * .98 * math.sin(q) - .02, z + .02 * math.sin(q * 3) - math.sin(q) * .028 * (1 if tl > 0 else .4)) for q in a], [th * (1 + .12 * math.sin(q * 7)) for q in a], 14, closed=True), sc)
                O.append(s.part('chest', b, 'scarf')); b = Build(); pts = [(0, 0, 0), (.02, .055, -.1), (.03, .062, -.25), (.03, .05, -.42)]
                b.add(g_tube([V(pts[0]).lerp(V(pts[3]), q) + V((0, .07 * math.sin(q * pi), 0)) for q in np.linspace(0, 1, 9)], [.05, .06, .066, .07, .072, .073, .074, .074, .07], 14, .3), sc); [b.tube([(.03 + (i - 2.5) * .021, .045, -.41), (.03 + (i - 2.5) * .023, .045, -.5)], .006, sc, n=5) for i in range(6)]
                s.tail = s.part('chest', b, 'scarftail'); s.tail.location = (-.09, .185, .82); O.append(s.tail); O += shoe(L['shoe'], 0x4a3222, .13)
    def _chest_y(s, x, z):
        """Приблизительная поверхность груди в координатах кости chest."""
        a = math.sqrt(max(0, 1 - (x / (.33 * s.k)) ** 2 - ((z - .55) / .42) ** 2)) * .2; b = math.sqrt(max(0, 1 - (x / (.27 * s.k)) ** 2 - ((z - .16) / .3) ** 2)) * .165; return max(a, b, .1 if z < .86 else .06) + .012

    # ------------------------------------------------ глаза, брови, рот
    def _face(s):
        L = s.L; C = s.headC; white, dark = paint(0xfbf8f2, .15, 0, coat=.8), paint(0x120c0a, .1, 0, coat=.8); shine = glow(0xffffff, 1.6); big = L.get('eye', 1.08 if s.slim else 1.)
        at = s.headobj.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.asarray(s.H0, np.float32).ravel())
        cap = lambda r, a0, a1=0: g_lathe([(r * math.sin(x), r * math.cos(x)) for x in np.linspace(math.radians(a0), math.radians(a1), 7)], 28)
        ir = paint(L['iris'], .15, .3, 9., 0, coat=.8); rim = paint(int(np.dot([(L['iris'] >> q & 255) // 3 for q in (16, 8, 0)], [65536, 256, 1])), .2, 0, coat=.8); lidm = paint(L['skin'], .5, .0); lash = paint(0x20130d, .6, 0)
        s.eyes = []
        for sx in (-1, 1):
            ex, ez = sx * .128, .012; e = empty('eye'); s.attach(e, 'head'); r = .079 * big; e.location = (ex, .232, C + ez); e.scale = (r * 1.02, r * .98, r * 1.1); e.rotation_euler = (0, 0, -sx * .1); up = R('X', -90)
            Build().add(g_ball(1., 32), white).obj('sclera', parent=e); b = Build()
            b.add(cap(1.012, 37), rim, up); b.add(cap(1.02, 32.5), ir, up); b.add(cap(1.03, 17), dark, up); b.add(cap(1.04, 7.5), shine, R('X', 17) @ R('Z', 13) @ up); b.add(cap(1.04, 3.4), shine, R('X', -13) @ R('Z', -13) @ up); io = b.obj('iris', parent=e)
            half = g_lathe([(1.075 * math.cos(x), 1.075 * math.sin(x)) for x in np.linspace(0, pi / 2, 9)], 32); u = Build().add(half, lidm)
            q = np.linspace(.12, pi - .12, 16); u.add(g_tube([(1.09 * math.cos(a), 1.09 * math.sin(a), .0) for a in q], [.02 + (.055 if L.get('lashes') else .032) * math.sin(a) for a in q], 8), lash)
            if L.get('lashes'):
                for a in np.linspace(.3, 1.1, 5): aa = a if sx > 0 else pi - a; f_ = 1.12 + .1 * (1 - abs(a - .5) / 1.3); u.add(g_tube([(1.08 * math.cos(aa), 1.08 * math.sin(aa), 0), (1.14 * math.cos(aa), 1.18 * math.sin(aa), .03), (f_ * math.cos(aa) * 1.04, (f_ + .08) * math.sin(aa), .17)], [.026, .018, .004], 5), lash)
            u = u.obj('lidU', parent=e); lo = Build().add(half, lidm, S(1, 1, -1)); lo.add(g_tube([(1.08 * math.cos(a), 1.08 * math.sin(a), -.0) for a in q], .014, 6), paint(int(L['skin']) - 0x301c18, .6, 0)); lo = lo.obj('lidD', parent=e)
            br = Build(); w = .078; th = .0125 if s.slim else .0175; xs = np.linspace(-1, 1, 11)                      # x: −1 внутрь, +1 наружу
            br.add(g_tube([(sx * x * w, -(max(0, x)) ** 2 * .022, .014 * (1 - x * x) - .008 * x) for x in xs], [th * (.62 + .55 * (1 - ((x + .35) / 1.35) ** 2)) if x < .95 else th * .15 for x in xs], 10, .75), paint(L['brow'], .8, .3, 30)); br = br.obj('brow'); s.attach(br, 'head'); s.eyes.append((sx, e, io, u, lo, br))
        s.n = 25; s.mouth = {}
        for name, mat, rows in (('hole', paint(0x4a1a18, .7, 0), 6), ('teeth', paint(0xfbf6ea, .25, 0, coat=.4), 3), ('tongue', paint(0xcf6a66, .4, 0), 3)):
            me = bpy.data.meshes.new(name); n = s.n; me.from_pydata([(0, 0, 0)] * (n * rows), [], [[r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i] for r in range(rows - 1) for i in range(n - 1)]); me.materials.append(mat)
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); s.attach(o, 'head'); s.mouth[name] = (o, rows)
        ring = 2 * s.n - 2; me = bpy.data.meshes.new('lips'); q = 10; me.from_pydata([(0, 0, 0)] * (ring * q), [], [[i * q + j, i * q + (j + 1) % q, ((i + 1) % ring) * q + (j + 1) % q, ((i + 1) % ring) * q + j] for i in range(ring) for j in range(q)])
        sk = np.array([(L['skin'] >> a) & 255 for a in (16, 8, 0)]) * (np.array([.88, .46, .5]) if s.slim else np.array([.8, .62, .6])); me.materials.append(paint(int(np.dot(sk.astype(int), [65536, 256, 1])), .38, .04)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new('lips', me); bpy.context.scene.collection.objects.link(o); s.attach(o, 'head'); s.mouth['lips'] = (o, q)
        if L.get('mustache'):
            b = Build()
            for x in (-1, 1):
                for j in range(5): b.add(g_tube([(x * u_, float(s.front(x * u_, z)) + .012, C + z) for u_, z in ((.006, -.135 - j * .006), (.05, -.15 - j * .007), (.1, -.158 - j * .004), (.145, -.14 + j * .005))], [.014, .017, .012, .003], 8), paint(L['hair'], .6, .3, 20))
            s.part('head', b, 'mustache')
        s._fk = None; P = s.H0 - np.array([0, 0, HIP + WAIST + NECK]); x, y, z = P[:, 0], P[:, 1], P[:, 2] - C; G = lambda cx, cy, cz, r: np.exp(-((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) / (2 * r * r))
        s.wApple = [G(sx * .15, .255, -.088, .056) for sx in (-1, 1)]; s.wDimple = [G(sx * .128, .3, -.175, .022) for sx in (-1, 1)]; s.wChin = G(0, .24, -.32, .06)
        r = random.Random(s.seed * 7 + 3); s.bl = [r.uniform(.4, 2.4)]
        while s.bl[-1] < 40: s.bl.append(s.bl[-1] + (r.uniform(.28, .4) if r.random() < .14 else r.uniform(1.7, 4.4)))
        s.sac = [(r.uniform(-1, 1), r.uniform(-.6, .6)) for _ in range(97)]
    def _lid(s, t):
        """Моргание: веко падает быстро, поднимается мягко; промежутки неравномерные, иногда двойное."""
        q = min((t - b for b in s.bl if t - b > -.08), default=9, key=abs); return smooth((-q) / .07) if q < 0 else smooth((q - .025) / .15)
    def _mouth(s, f):
        n = s.n; W = .098 * f['w'] * (1 - .5 * f['rnd']); x = np.linspace(-1, 1, n); xs = np.sin(x * pi / 2); arc = np.sqrt(np.maximum(0, 1 - xs ** 2)); o = max(0., f['open']); sm = f['smile']; C = s.headC
        base = -.193 + sm * (.036 + .01 * f['cheek']) * (xs ** 2 - .4) + f['skew'] * .014 * xs; cup = .004 * np.cos(xs * pi) * (1 - o) * .8
        up = base + arc * o * (.014 + .04 * f['rnd'] + .012 * (sm < 0)) + cup; lo = base - arc * o * (.118 - .035 * f['rnd']) + cup; X = xs * W
        def put(name, P): ob = s.mouth[name][0]; ob.data.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); ob.data.update()
        fr = lambda X_, Z_: np.maximum(s.front(X_, Z_), s.front(X_, np.minimum(Z_ + o * .05, -.13))) - .004 * 0
        def sheet(a, b, rows, off): return np.concatenate([np.stack([X, fr(X, a + (b - a) * r) + off, a + (b - a) * r + C], 1) for r in np.linspace(0, 1, rows)])
        d = np.maximum(up - lo, 0); put('hole', sheet(up, lo, 6, .003)); put('teeth', sheet(up, up - np.minimum(d * .7, .027) * f['teeth'], 3, .005)); put('tongue', sheet(lo + np.minimum(d * .42, .036), lo, 3, .0045))
        for k in ('teeth', 'tongue', 'hole'): s.mouth[k][0].hide_render = bool(o < .05 or (k == 'teeth' and f['teeth'] < .1))
        CC = np.concatenate([np.stack([X, up], 1), np.stack([X, lo], 1)[1:-1][::-1]]); P = np.stack([CC[:, 0], fr(CC[:, 0], CC[:, 1]) + .001, CC[:, 1] + C], 1); q = 10; a = np.linspace(0, 2 * pi, q, endpoint=False)
        prof = np.concatenate([arc, arc[1:-1][::-1]]) ** .6; r = ((.0125 if s.slim else .0088) * prof + .0015) * (1 - .15 * o); up_ = np.concatenate([np.ones(n), -np.ones(n - 2)]); rz = r * (1.05 if not s.slim else 1.); O = np.stack([np.stack([P[:, 0], P[:, 1] + r * .62 * math.cos(b), P[:, 2] + up_ * (rz * .75) + rz * math.sin(b)], 1) for b in a], 1); put('lips', O.reshape(-1, 3))
    def _apply_face(s, f, t):
        f = mix_face(f, f, 0); b = s._lid((t + s.blink_off) % 40) if s.blink else 1.
        # микромимика: брови, уголки губ и взгляд никогда не застывают
        lv = s.alive; f['brow'] += wob(t, s.seed + 11, .9) * .07 * lv; f['browR'] += wob(t, s.seed + 12, .8) * .07 * lv; f['smile'] += wob(t, s.seed + 13, .6) * .05 * lv; f['low'] += .06 * lv * max(0, wob(t, s.seed + 14, .7)); u = t / .83 + s.seed * .37; i = int(u); k = smooth((u - i) / .09); p, q = s.sac[i % 97], s.sac[(i + 1) % 97]; f['gx'] += lerp(p[0], q[0], k) * .055 * lv; f['gz'] += lerp(p[1], q[1], k) * .05 * lv; f['low'] += .35 * f['cheek'] * (f['low'] < .6)
        key = tuple(round(v, 3) for v in f.values()) + (round(b, 2), round(s.gaze[0], 3), round(s.gaze[1], 3))
        if key == s._fk: return
        s._fk = key; s.blushN.outputs[0].default_value = .16 + f['blush'] * .62; C = s.headC
        for sx, e, ir, u, lo, br in s.eyes:
            op = (f['lid'] if sx < 0 else f['lidR']) * b; low = f['low'] * (.6 if op > .1 else 1); gx, gz = clamp(s.gaze[0] + f['gx'], -1, 1), clamp(s.gaze[1] + f['gz'], -1, 1); ir.rotation_euler = (gz * .38, 0, -gx * .52)
            u.rotation_euler = (lerp(-.32, .62, clamp(op, 0, 1.3)) + gz * .2 * (op > .2), sx * f['ang'] * .1, 0); lo.rotation_euler = (-lerp(.6, .3, clamp(low * .8 + (1 - clamp(op * 1.4)) * .9)), 0, 0)
            r = f['brow'] if sx < 0 else f['browR']; bx, bz = sx * (.13 - .014 * max(0, -f['ang'])), .143 + r * .034 + .008 * (op - 1); br.location = (bx, float(s.front(bx, bz)) + .004, C + bz); br.rotation_euler = (-.35, sx * f['ang'] * .42, -sx * .28)
        D = s.H0.copy(); o = max(0, f['open']); sm = f['smile']; D[:, 2] -= s.wJaw * o * .082 * (1 - .3 * f['rnd']); D[:, 1] -= s.wJaw * o * .018
        for i, sx in enumerate((-1, 1)):
            g = max(0, sm) + f['low'] * .3; ap = s.wApple[i] * (max(0, sm) * .5 + f['cheek']); D[:, 2] += s.wCheek[i] * .02 * g + s.wCorner[i] * sm * .013 + ap * .02; D[:, 1] += s.wCheek[i] * .012 * g + ap * .02 - s.wDimple[i] * .013 * max(0, sm); D[:, 0] += sx * (ap * .01 + s.wCorner[i] * .02 * (f['w'] - 1 + max(0, sm) * .3) + s.wPuff * f['puff'] * .02 * (np.sign(D[:, 0]) == sx))
        D[:, 2] += s.wBrow * .012 * f['brow']; me = s.headobj.data; me.vertices.foreach_set('co', D.astype(np.float32).ravel()); me.update(); s._mouth(f)

    # ------------------------------------------------ волосы: сотни прядей с прожилками
    def _hair(s):
        st = s.L['style']; rnd = random.Random(5); C = s.headC; c0 = np.array(rgb(s.L['hair'])); m, nt, bs = bpy.data.materials.new('hair'), None, None; m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
        bs.inputs['Roughness'].default_value = .42; bs.inputs['Specular IOR Level'].default_value = .5; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'streak'; r = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(at.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], bs.inputs['Base Color'])
        e = r.color_ramp.elements; e[0].color = (*(c0 * .5), 1); e[1].color = (*np.minimum(1, c0 * 2.1 + .015), 1); r.color_ramp.elements.new(.5).color = (*c0, 1); s.hairmat = m
        def tuft(objs, pivot):
            """objs: [(точки, радиусы, плоскость)] → один подвижный пучок."""
            b = Build(); vals = []
            for pts, rr, fl in objs:
                n = 10; b.add(g_tube([p - pivot for p in pts], rr, n, fl), m); row = [clamp(rnd.gauss(.5, .24)) for _ in range(n)]; sh = rnd.uniform(-.12, .12); vals += [clamp(row[j] + sh + .12 * i / len(pts)) for i in range(len(pts)) for j in range(n)]
            o = b.obj('hair'); a = o.data.attributes.new('streak', 'FLOAT', 'POINT'); a.data.foreach_set('value', vals); s.attach(o, 'head'); o.location = pivot; return o
        def bez(a, b_, c_, n=9): return [a.lerp(b_, i / n).lerp(b_.lerp(c_, i / n), i / n) for i in range(n + 1)]
        def rad(r_, n, tip=3): return [r_ * (.55 + .6 * math.sin(min(1, .12 + i / n * .95) * pi)) * (1 - (i / n) ** tip * .93) for i in range(n + 1)]
        E_ = V((.315, .355, .335)); C0 = V((0, -.03, C + .09)); sc = lambda az, el, k=1.: C0 + V((E_.x * k * math.cos(el) * math.sin(az), E_.y * k * math.cos(el) * math.cos(az), E_.z * k * math.sin(el)))
        # подложка, срезанная по линии роста волос
        P, N, F = g_ball(1., 48); front_z = .52; keep = lambda v: v[2] > front_z - 1.05 * clamp((.62 - v[1]) / .62) ** 1.3 - (.0 if v[1] > 0 else (.12 if st != 'waves' else .3))
        b = Build(); b.add((P * np.array(E_) * 1.03, N, [q for q in F if all(keep(P[i]) for i in q)]), paint(int(s.L['hair']), .6, .2, 6.), T(*C0)); s.part('head', b, 'haircap')
        groups = {}
        def put(key, piv, item): groups.setdefault(key, (piv, []))[1].append(item)
        if st in ('messy', 'short'):
            M = st == 'messy'; ln0 = .235 if M else .16
            for el, cnt in ((1.45, 5), (1.2, 11), (.95, 16), (.7, 20), (.45, 22), (.2, 22), (-.05, 20), (-.3, 16), (-.52, 12)):
                for i in range(cnt):
                    az = (i + rnd.random() * .6) / cnt * 2 * pi; az = (az + pi) % (2 * pi) - pi; fr = math.cos(az)
                    if el < .5 and fr > (.7 if el > .15 else .5) or el < .0 and fr > .12 or el < -.2 and fr > -.25: continue
                    p = sc(az, el, 1.0); o = (p - C0).normalized(); side = 1 if az > -.35 else -1; ln = ln0 * rnd.uniform(.8, 1.25) * (1.25 if el > .4 and fr > .1 else 1) * (.75 if el < 0 else 1)
                    swirl = V((math.cos(az), -math.sin(az), 0)); d = (V((.75, .5, .05)) if fr > .1 else V((.55, -.45, -.25))) if el > .6 else V((math.sin(az) * .12, math.cos(az) * .1 - .3, -.95)) + swirl * .25
                    j = V((rnd.gauss(0, .17), rnd.gauss(0, .17), rnd.gauss(.0, .1))) * (1 if M else .5); lift = (.12 if M else .1) * (1 if el > .6 else .55)
                    a, c_ = p - o * .02, p + (d + o * lift + j).normalized() * ln; mid = p + (o * (.72 if el > .3 else .3) + d * .5 + j * .3).normalized() * ln * .55; put((round(az / 1.05), el > .8), sc(round(az / 1.05) * 1.05, .9 if el > .8 else .3, .95), (bez(a, mid, c_), rad(rnd.uniform(.044, .06) * (1 if M else .8), 9, 6), .5))
            for i in range(15 if M else 7):                # чёлка набок
                x = -.2 + i * (.4 / (14 if M else 6)); p = sc(math.asin(clamp(x / .32, -1, 1)), .82, 1.01); L_ = rnd.uniform(.75, 1.1) * (1 if M else .5); put(('fr', i // 4), sc(x * 2, .95), (bez(p + V((-.05, -.1, .03)), p + V((.02, .1, .1)) * L_, p + V((.12 + rnd.gauss(0, .03), .06, -.1 + rnd.gauss(0, .03))) * L_), rad(.042, 9, 5), .5))
        elif st == 'quiff':
            def top(u, k, r_, l0=0., l1=1., wob_=0.):         # прядь ото лба через макушку назад
                pts = []; n = 13
                for i in range(n + 1):
                    a = lerp(l0, l1, i / n); ps = u * 1.02 + .5 * (a - .12) * (1 - .75 * abs(u)) + wob_ * math.sin(a * 5); ph = math.radians(lerp(40 + 9 * abs(u), 158, a)); kk = k + s.L.get('puff', .21) * math.exp(-((a - .2) / .17) ** 2) * (1 - .85 * u * u) * (1 + .3 * u) + .02 * (1 - a)
                    pts.append(C0 + V((E_.x * kk * math.sin(ps), E_.y * kk * math.cos(ps) * math.cos(ph) + .02 * math.exp(-((a - .12) / .12) ** 2), E_.z * kk * math.cos(ps) ** .6 * math.sin(ph))))
                return pts, [r_ * (.62 + .5 * math.sin(min(1, .1 + i / n * .95) * pi)) * (1 - (i / n) ** 5 * .9) * min(1, .35 + i * .33) for i in range(n + 1)], .5
            for i in range(13): u = -1 + i / 6; put(('top', 0), sc(0, 1.3, .9), top(u, 1.0, .07))
            for i in range(13): u = -.96 + i * .16 + rnd.uniform(-.02, .02); put(('top', 1 + i // 5), sc(u, 1.2, .9), top(u, 1.05 + rnd.uniform(-.01, .025), rnd.uniform(.056, .072), rnd.uniform(0, .02) if i % 3 else rnd.uniform(.1, .3), rnd.uniform(.72, 1.), rnd.uniform(-.05, .05)))
            for el, cnt in ((.62, 22), (.42, 24), (.22, 24), (.02, 22), (-.18, 18), (-.34, 14)):   # короткие бока и затылок
                for i in range(cnt):
                    az = (i + rnd.random() * .4) / cnt * 2 * pi; az = (az + pi) % (2 * pi) - pi; fr = math.cos(az); sg = 1 if az > 0 else -1
                    if fr > (.52 if el > .3 else .42 if el > .1 else .3 if el > -.1 else -.25): continue
                    p = sc(az, el, 1.0); o = (p - C0).normalized(); bk = V((math.cos(az) * sg, -math.sin(az) * sg, 0)); d = (bk * (.9 if fr > -.6 else .25) + V((0, 0, -.55 - .5 * (fr < -.5)))).normalized(); ln = rnd.uniform(.15, .2) * (.75 if fr < -.3 else 1.)
                    put(('side', sg, fr < -.3), sc(sg * 1.5, .2, .95), (bez(p - d * .05 + o * .004, p + d * ln * .5 + o * .03, p + d * ln - o * (.012 if el > 0 else .04)), rad(rnd.uniform(.04, .05), 9, 5), .42))
            for sg in (-1, 1): put(('side', sg, False), sc(sg * 1.5, .2, .95), (bez(sc(sg * 1.3, .5, 1.), sc(sg * 1.22, .1, 1.02), sc(sg * 1.3, -.3, .985)), rad(.036, 9, 3), .36))
            s.cow = []                                         # утренние вихры: видны, пока волосы растрёпаны
            for i, (az, el, l_) in enumerate(((.3, 1.15, .24), (-.7, 1.0, .2), (2.4, 1.05, .26), (-2.5, .8, .22), (1.2, .7, .2), (.1, .85, .2), (-1.5, .6, .17))):
                p = sc(az, el, 1.06); o = (p - C0).normalized(); q = V((rnd.uniform(-1, 1), rnd.uniform(-1, .4), .2)); s.cow.append(tuft([(bez(p - o * .03 + q * .02 * j, p + o * l_ * .7 + q * .02 * j, p + o * l_ + q * l_ * (.35 + .12 * j)), rad(.032, 9, 3), .55) for j in (-1, 0, 1)], p - o * .03))
        else:
            part = -.1
            for sd in (-1, 1):                              # от пробора вниз волнами
                for i in range(26):
                    q = (i + rnd.random() * .5) / 26; y = lerp(.24, -.36, q); top = C0 + V((part * (1 - q), y, math.sqrt(max(.02, 1 - (y / .37) ** 2)) * E_.z * 1.02)); az = sd * lerp(.92, pi - .05, q ** .85); hang = sc(az, -.0, 1.1 + rnd.uniform(0, .1)); hi = sc(az, .55, 1.12 + rnd.uniform(0, .05)); L_ = rnd.uniform(.74, .88) * (1. if q > .25 else .92); n = 20; out = V((math.sin(az), math.cos(az), 0)); tan = V((math.cos(az), -math.sin(az), 0)); ph = i * .32 + sd; pts = []
                    for a in np.linspace(0, 1, 9)[:-1]: pts.append(bez(top, hi + V((0, 0, .06)), hang, 8)[round(a * 8)])
                    for a in np.linspace(0, 1, n - 8): w = a * a * .5 + a * .5; pts.append(hang + V((0, 0, -L_ * a)) + tan * math.sin(a * 7.5 + ph) * .05 * w * 1.5 + out * (math.cos(a * 7.5 + ph) * .038 * w * 1.5 + .06 * math.sin(a * pi) - .02 * a) + V((0, .03 * a * (q < .3), 0)))
                    nn = len(pts) - 1; put((sd, i // 5), sc(az, .3, .95), (pts, [rnd.uniform(.05, .064) * (.62 + .5 * math.sin(min(1, k / nn * 1.05) * pi)) * (1 - (k / nn) ** 4 * .92) for k in range(nn + 1)], .55))
            for i in range(9): i *= 1.6; x = part - .02 + i * .025; p = C0 + V((part + i * .004, .22 - i * .012, E_.z * .86)); put(('fr', 0), p, (bez(p, V((x + .05, .38 - max(0, x) * .3, C + .36)), V((.17 + i * .011, .3 - i * .014, C + .12 - i * .02)), 10), rad(.054, 10, 5), .45))
            b = Build(); h = V((.262, .2, C + .2))
            for i in range(6): a = i * pi / 3; b.ball(.021, 0xf7efe0, h.x + math.cos(a) * .012, h.y + math.cos(a) * .026, h.z + math.sin(a) * .029, sc=(.6, 1, 1))
            b.ball(.015, 0xe0a63c, h.x + .014, h.y + .006, h.z); s.part('head', b, 'flower')
        for i, (key, (piv, items)) in enumerate(sorted(groups.items(), key=lambda x: str(x[0]))): s.locks.append((tuft(items, piv), i * 1.7, .18 if st == 'waves' and key[0] != 'fr' else (.06 if st == 'waves' else .16 if st == 'quiff' else .55)))

    # ------------------------------------------------ поза
    hq = None; lag = None
    def reset(s):
        s.hip = V((0, 0, HIP - .03)); s.heading = 0.; s.pitch = 0.; s.roll = 0.; s.spin = 0.; s.spine = [0., 0., 0.]; s.pelv = [0., 0., 0.]; s.head = [0., 0., 0.]; s.gaze = [0., 0.]
        s.hands = {'L': None, 'R': None}; s.poles = {'L': None, 'R': None}; s.hdir = {'L': None, 'R': None}; s.palm = {'L': None, 'R': None}; s.curl = {'L': .35, 'R': .35}
        s.feet = {'L': None, 'R': None}; s.fpitch = {'L': 0., 'R': 0.}; s.fyaw = {'L': .1, 'R': -.1}; s.kpole = None; s.face = FACES['neutral']; s.blink = True; s.blink_off = 0.; s.wind = 0.; s.windir = 1.; s.mess = 0.; s.look = None; s.lookw = 1.; s.breath = 1.; s.alive = 1.; s.shrug = 0.
        return s
    def stand(s, x, y, heading, z=0.): s.hip = V((x, y, z + HIP - .03)); s.heading = heading; s.ground = z; return s
    def body(s): return Matrix.Translation(s.hip) @ Matrix.Rotation(s.heading, 4, 'Z') @ Matrix.Rotation(s.pitch, 4, 'X') @ Matrix.Rotation(s.roll, 4, 'Y') @ Matrix.Rotation(s.spin, 4, 'Z')
    def b(s, x, y, z): """Точка в системе тела (0 — таз) → мир."""; return s.body() @ V((x, y, z))
    def fl(s, x, y, z=0): """Точка на полу относительно персонажа."""; m = Matrix.Translation((s.hip.x, s.hip.y, getattr(s, 'ground', 0.))) @ Matrix.Rotation(s.heading, 4, 'Z'); return m @ V((x, y, z))
    def hang(s, n, fw=0., out=0., up=0.):
        x = (-1 if n == 'L' else 1) * (s.sw + .13 + out); return s.b(x, .07 + fw, WAIST + SHOULDER[1] - UARM - FARM + .045 + up)

    def apply(s, t):
        if not hasattr(s, 'hrec'): s.hrec = {}
        B = s.body(); br = math.sin(t * 2.1 + s.seed) * .5 * s.breath; F = s.F
        rot = lambda e: Euler((e[0], e[1], e[2]), 'XYZ').to_matrix().to_4x4()
        F['pelvis'] = B @ rot(s.pelv)
        F['chest'] = F['pelvis'] @ T(0, 0, WAIST) @ rot((-s.spine[0] + br * .014 + wob(t, s.seed) * .008, s.spine[1] + wob(t, s.seed + 1, .45) * .014 * s.alive, s.spine[2] + wob(t, s.seed + 6, .4) * .012 * s.alive))
        hd = [s.head[0], s.head[1], s.head[2]]; nk = F['chest'] @ T(0, 0, NECK)
        if s.look is not None:
            d = nk.inverted() @ V(s.look) - V((0, .2, s.headC)); yaw = math.atan2(-d.x, d.y); pt = math.atan2(d.z, math.hypot(d.x, d.y)); yaw = clamp(yaw, -1.35, 1.35)
            hd[0] += clamp(pt, -.75, .75) * .6 * s.lookw; hd[2] += yaw * .72 * s.lookw; g = (clamp(-(yaw * .28) / .5, -1, 1), clamp(pt * .4 / .42, -1, 1)); s.gaze = [s.gaze[0] + g[0] * s.lookw, s.gaze[1] + g[1] * s.lookw]
        F['head'] = nk @ Euler((hd[0] + wob(t, s.seed + 2, .7) * .014, hd[1] + wob(t, s.seed + 3, .5) * .018, hd[2] + wob(t, s.seed + 4, .5) * .016), 'XYZ').to_matrix().to_4x4()
        bodyR = B.to_3x3(); s.hdrec = F['head'].copy()
        for n, sx in (('L', -1), ('R', 1)):
            sh = F['chest'] @ V((sx * s.sw, 0, SHOULDER[1] + s.shrug + br * .006)); tgt = V(s.hands[n]) if s.hands[n] is not None else s.hang(n)
            pole = V(s.poles[n]) if s.poles[n] is not None else F['chest'].to_3x3() @ V((sx * .5, -1, -.45)); el, wr = ik(sh, tgt, UARM, FARM, pole)
            f1 = -pole.normalized(); F['uarm' + n] = frame_from(sh, el - sh, f1); F['farm' + n] = frame_from(el, wr - el, (el - sh).normalized().rotation_difference((wr - el).normalized()) @ F['uarm' + n].to_3x3().col[1])   # без перекручивания в локте
            hd_ = V(s.hdir[n]) if s.hdir[n] is not None else (wr - el).normalized() + V((0, 0, -.1)); pm = V(s.palm[n]) if s.palm[n] is not None else F['chest'].to_3x3() @ V((-sx, .25, 0))
            H = frame_from(wr, hd_, pm)
            if s.hq is None: s.hrec[n] = H.to_quaternion()
            elif n in s.hq: H = Matrix.Translation(wr) @ s.hq[n].to_matrix().to_4x4()       # сглаженный поворот кисти
            F['hand' + n] = H; q = (F['farm' + n].to_3x3().inverted() @ H.to_3x3()).to_quaternion(); tw = 2 * math.atan2(q.z, q.w); tw = clamp((tw + pi) % (2 * pi) - pi, -2.85, 2.85); F['tw' + n] = F['farm' + n] @ Matrix.Rotation(tw, 4, 'Z'); c = s.curl[n]                       # +Y кисти — сторона ладони
            for i in range(4):
                a = c * 1.4 + (1.5 - i) * .05 * sx; F[f'f{i}a{n}'] = H @ T(FX[i], 0, s.fz(i)) @ Matrix.Rotation(-(i - 1.5) * .07 * (1 - c), 4, 'Y') @ Matrix.Rotation(a, 4, 'X'); F[f'f{i}b{n}'] = F[f'f{i}a{n}'] @ T(0, 0, -.085) @ Matrix.Rotation(a * 1.05, 4, 'X')
            F['tha' + n] = H @ T(-sx * .075, .03, -.05) @ Matrix.Rotation(sx * .5 * (1 - c * .5), 4, 'Y') @ Matrix.Rotation(.25 + c * .75, 4, 'X'); F['thb' + n] = F['tha' + n] @ T(0, 0, -.08) @ Matrix.Rotation(c * .6, 4, 'X')
            hp = F['pelvis'] @ V((sx * LEGX, 0, -.01)); ft = s.feet[n]; ft = V(ft) if ft is not None else s.fl(sx * .185, 0)
            fy = s.heading + s.fyaw[n]; Q = Matrix.Rotation(fy, 4, 'Z') @ Matrix.Rotation(s.fpitch[n], 4, 'X')
            if s.pitch or s.roll: Q = (bodyR.to_4x4() @ Matrix.Rotation(s.fyaw[n], 4, 'Z') @ Matrix.Rotation(s.fpitch[n], 4, 'X'))
            # стопа вращается вокруг носка/пятки, чтобы не проваливаться сквозь пол
            pv = V((0, .22, 0)) if s.fpitch[n] < 0 else V((0, -.1, 0)); ank = ft + (Matrix.Rotation(fy, 4, 'Z') @ pv if not (s.pitch or s.roll) else V()) + Q @ (V((0, 0, ANKLE)) - (pv if not (s.pitch or s.roll) else V()))
            kp = V(s.kpole) if s.kpole is not None else bodyR @ V((sx * .12, 1, .15)); kn, an = ik(hp, ank, THIGH, SHIN, kp)
            F['thigh' + n] = frame_from(hp, kn - hp, kp); F['shin' + n] = frame_from(kn, an - kn, kp); Q = Q.copy(); Q.translation = an; F['foot' + n] = Q
        pb = s.arm.pose.bones
        P = {n: F[n] @ s.F0[n].inverted() @ s.rest[n] for n in s.order}
        for n in s.order:
            p = s.par[n]; pb[n].matrix_basis = (s.rest[n].inverted() @ P[n]) if not p else ((s.rest[p].inverted() @ s.rest[n]).inverted() @ (P[p].inverted() @ P[n]))
        if getattr(s, 'tail', None): s.tail.rotation_euler = (-.12 - .1 * math.sin(t * 2.3) - s.wind * (.5 + .2 * math.sin(t * 9)), s.wind * .5 * s.windir + math.sin(t * 1.7) * .04, 0)
        for i, o in enumerate(getattr(s, 'cow', ())): q = clamp(s.mess * 2.2 - i * .06); o.scale = (max(.01, q),) * 3; show(o, q > .05); o.rotation_euler = (math.sin(t * 9 + i) * .2 * s.wind, math.sin(t * 7 + i * 2) * .2 * s.wind, 0)
        for o, ph, k in s.locks:
            w = s.wind * (.45 if s.L['style'] == 'quiff' else 1.); o.rotation_euler = ((math.sin(t * 13 + ph) * .16 * w + s.mess * math.sin(ph * 3) * .25) * k + math.sin(t * 1.9 + ph) * .012, (s.windir * w * (.5 + .22 * math.sin(t * 17 + ph)) + s.mess * math.cos(ph * 5) * .3) * k, (math.sin(t * 11 + ph * 2) * .12 * w) * k)
        if s.lag is not None:                                 # пряди запаздывают за головой
            for o, ph, k in s.locks: g = min(1., k * 3.2) * (.8 + .4 * math.sin(ph)); o.rotation_euler = [a + clamp(b_ * g, -.16, .16) for a, b_ in zip(o.rotation_euler, s.lag)]
        s._apply_face(s.face, t)

    # ------------------------------------------------ помощники
    def palm_at(s, n, k=.14, off=.0): """Точка хвата в ладони."""; return s.F['hand' + n] @ V((0, .045 + off, -k))
    def hold(s, o, n, m=Matrix(), k=.15): o.rotation_mode = 'QUATERNION'; w = s.F['hand' + n] @ T(0, .05, -k) @ m; o.matrix_world = w
    def reach(s, n, p, k=1., dir=None, palm=None, curl=None, base=None):
        """Плавно тянет кисть так, чтобы пальцы оказались в точке p."""
        base = V(base) if base is not None else (V(s.hands[n]) if s.hands[n] is not None else s.hang(n)); d = V(dir).normalized() if dir is not None else None
        tgt = V(p) - (d * .17 if d else V()); s.hands[n] = base.lerp(tgt, k)
        if d and k > .02: b0 = V((0, 0, -1)); s.hdir[n] = b0.lerp(d, k)
        if palm is not None and k > .02: sx = -1 if n == 'L' else 1; s.palm[n] = (Matrix.Rotation(s.heading, 3, 'Z') @ V((-sx, .25, 0))).lerp(V(palm), k)
        if curl is not None: s.curl[n] = lerp(s.curl[n], curl, k)
    def eye_pos(s): return s.F['head'] @ V((0, .32, s.headC + .01))
    def head_pos(s): return s.F['head'] @ V((0, 0, s.headC))
    def sit(s, x, y, heading, seat, k=1.):
        """Поза сидя: таз на сиденье, ступни на полу впереди."""
        s.hip = V((x, y, lerp(HIP - .03, seat + .15, k))); s.heading = heading; s.ground = 0.
        for n, sx in (('L', -1), ('R', 1)): s.feet[n] = s.fl(sx * .18, .82 * k)

class Walk:
    """Ходьба по ломаной с фиксацией опорной стопы на земле, переносом веса и противоходом рук."""
    def __init__(s, pts, t0, t1, step=.95, z=0., heading_end=None, ease_in=.35, ease_out=.35):
        s.p = [V((*q, 0)) for q in pts]; s.t0, s.t1, s.z = t0, t1, z; s.len = [0.]
        for a, b in zip(s.p, s.p[1:]): s.len.append(s.len[-1] + (b - a).length)
        s.D = s.len[-1]; s.n = max(1, round(s.D / step)); s.step = s.D / s.n; s.he = heading_end; s.a, s.b = ease_in, ease_out
    def dist(s, t):
        T_ = s.t1 - s.t0; q = clamp(t - s.t0, 0, T_); a, b = min(s.a, T_ / 2), min(s.b, T_ / 2); v = s.D / (T_ - a / 2 - b / 2)
        d = v * q * q / (2 * a) if q < a else v * (q - a / 2); r = T_ - q
        return s.D - v * r * r / (2 * b) if r < b else d
    def at(s, d):
        d = clamp(d, 0, s.D); i = 1
        while i < len(s.p) - 1 and d > s.len[i]: i += 1
        return s.p[i - 1].lerp(s.p[i], (d - s.len[i - 1]) / (s.len[i] - s.len[i - 1]))
    def dirn(s, d):
        v = s.at(min(s.D, d + .45)) - s.at(max(0, d - .45)); return math.atan2(-v.x, v.y)
    def speed(s, t): return (s.dist(t + .02) - s.dist(t - .02)) / .04
    def do(s, A, t, arms=1., amp=1.):
        """Возвращает фазу 0…n (целое = удар пятки)."""
        d = s.dist(t); u = d / s.step; pos = s.at(d); h = s.dirn(d); settle = ease(t, s.t1 - .25, s.t1 + .15)
        if s.he is not None:
            dh = (s.he - h + pi) % (2 * pi) - pi; h += dh * ease(t, s.t1 - .45, s.t1 + .2)
        mv = clamp(s.speed(t) / 1.2); A.heading = h; A.ground = s.z; i = int(min(u, s.n - 1e-6)); f = u - i
        side = lambda q, sx: V((math.cos(q), math.sin(q), 0)) * sx * .12
        # нога i-го шага переносится, другая стоит. Чётные шаги — правая.
        for n, sx, par in (('R', 1, 0), ('L', -1, 1)):
            if i % 2 == par: a, b = max(0, (i - 1) * s.step), min(s.D, (i + 1) * s.step); swing = True
            else: a = b = min(s.D, i * s.step); swing = False
            if s.n == i + 1 and swing: b = s.D
            k = smooth(clamp((f - .08) / .84)); q = lerp(a, b, k) if swing else a; base = s.at(q) + side(s.dirn(q), sx); lift = math.sin(k * pi) * .13 * mv if swing else 0
            stand = pos + side(h, sx * 1.45)
            A.feet[n] = V((*base.lerp(stand, settle).xy, s.z + lift * (1 - settle)))
            fp = (-.55 * math.sin(clamp(f * 2.2) * pi) * (f < .45) + .32 * smooth((f - .6) / .3) * (1 - smooth((f - .93) / .07))) if swing else (-.5 * smooth((f - .62) / .38) if i < s.n - 1 else 0) * 1.
            A.fpitch[n] = fp * mv * (1 - settle); A.fyaw[n] = -sx * .08
        ph = u * pi; sw = math.sin(ph) * (1 if True else 1); bob = -.05 * abs(math.cos(ph)) * mv; wt = (1 if i % 2 == 0 else -1)
        lat = -math.sin(f * pi) * wt * .055 * mv
        A.hip = V((pos.x + math.cos(h) * lat, pos.y + math.sin(h) * lat, s.z + HIP - .03 + bob - .06 * mv)); A.pelv = [0, math.sin(f * pi) * wt * -.045 * mv, -math.cos(ph) * .13 * mv * amp]
        A.spine = [.055 * mv, math.sin(f * pi) * wt * .05 * mv, math.cos(ph) * .2 * mv * amp]; A.head[2] += -math.cos(ph) * .05 * mv
        g = math.cos(ph) * mv * amp                     # +1: правая сзади → правая рука вперёд
        for n, sx in (('L', -1), ('R', 1)):
            if arms: q = g * sx * .42 * arms; A.hands[n] = A.hang(n, q + .06 * mv, .0, .06 * abs(q) + .07 * mv)
        return u
