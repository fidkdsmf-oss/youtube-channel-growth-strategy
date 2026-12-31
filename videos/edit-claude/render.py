"""Тёмный эдит 9:16 4K: OpenGL-шейдеры (Mesa llvmpipe) + кадры наших фильмов.

  python render.py                      # всё видео (без звука) -> out/video.mp4
  python render.py --stills 1,5,9       # контрольные кадры -> out/st_*.jpg
  python render.py --range 0 200 --o p0.mp4
Имя на финальной карточке берётся из EDIT_NAME / EDIT_SUB.
"""
import argparse, math, os, random, subprocess
import cv2
import moderngl
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from timeline import *

ROOT = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(ROOT, '..', 'film-01-bad-day', 'out', 'frames')
NAME, SUB = os.environ.get('EDIT_NAME', 'Claude'), os.environ.get('EDIT_SUB', '')
CORAL = (.85, .42, .28)

clamp = lambda x, a=0., c=1.: a if x < a else c if x > c else x
ease = lambda t, a, c: (lambda u: u * u * (3 - 2 * u))(clamp((t - a) / (c - a)))
eo = lambda u: 1 - (1 - clamp(u)) ** 3                 # быстрый старт, мягкий конец

ctx = moderngl.create_standalone_context(backend='egl')
quad = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4'))

VS = """#version 330
in vec2 p; out vec2 uv;
void main(){ uv = p*.5+.5; gl_Position = vec4(p,0,1); }"""   # uv.y = 0 — верх кадра

NOISE = """
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float s=0., a=.5; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
"""


def prog(fs, vs=VS):
    pr = ctx.program(vertex_shader=vs, fragment_shader='#version 330\nin vec2 uv; out vec4 o;\n' + fs)
    return pr, ctx.vertex_array(pr, [(quad, '2f', 'p')]) if vs == VS else None


def fbo(w, h, f='f2'):
    t = ctx.texture((w, h), 4, dtype=f); t.repeat_x = t.repeat_y = False
    return ctx.framebuffer([t]), t


def draw(P, target, blend=None, **u):
    pr, vao = P
    target.use()
    unit = 0
    for k, v in u.items():
        if k not in pr:
            continue
        if isinstance(v, moderngl.Texture):
            v.use(unit); pr[k].value = unit; unit += 1
        else:
            pr[k].value = v
    if blend:
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = (moderngl.ONE, moderngl.ONE) if blend == 'add' else (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
    else:
        ctx.disable(moderngl.BLEND)
    vao.render(moderngl.TRIANGLE_STRIP)


hdr, hdr_t = fbo(W, H)
half, half_t = fbo(W // 2, H // 2)
out8 = ctx.simple_framebuffer((W, H), components=3)
q1, q1t = fbo(W // 4, H // 4); q2, q2t = fbo(W // 4, H // 4)
e1, e1t = fbo(W // 8, H // 8); e2, e2t = fbo(W // 8, H // 8)

# ---------------------------------------------------------------- шейдеры
COPY = prog("uniform sampler2D tex; uniform float k; void main(){ o = vec4(texture(tex,uv).rgb*k,1); }")

SPARK = prog("""
uniform vec2 c; uniform float R, rot, grow, k, glowk; uniform vec3 col;
void main(){
  vec2 p = uv*vec2(2160,3840) - c; float d = 1e5;
  float L[12] = float[](1.0,.72,.92,.66,.98,.78,.88,.64,.96,.74,.86,.70);
  for(int i=0;i<12;i++){
    float a = rot + float(i)*6.2831853/12. + .09*sin(float(i)*7.3);
    vec2 v = vec2(cos(a),sin(a)); float len = R*L[i]*clamp(grow*1.6 - float(i)*.05,0.,1.);
    float h = clamp(dot(p,v),0.,max(len,1.)); float w = R*.052*(1.-.35*h/max(R,1.));
    if(len>1.) d = min(d, length(p-v*h)-w);
  }
  d = min(d, length(p)-R*.09*clamp(grow*3.,0.,1.));
  float a = smoothstep(1.5,-1.5,d);
  float g = exp(-max(d,0.)/(R*.20))*.42 + exp(-max(d,0.)/(R*.9))*.10;
  o = vec4(col*(a*1.05 + g*glowk)*k, 1);
}""")

INK = prog(NOISE + """
uniform float t, k; uniform vec3 ca, cb;
void main(){
  vec2 p = (uv-.5)*vec2(2.25,4.0);
  vec2 q = vec2(fbm(p+vec2(0.,t*.22)), fbm(p+vec2(5.2,1.3)-t*.17));
  vec2 r = vec2(fbm(p+3.*q+vec2(1.7,9.2)+t*.11), fbm(p+3.*q+vec2(8.3,2.8)-t*.09));
  float f = fbm(p+2.6*r);
  float vein = pow(clamp(1.-abs(f-.52)*5.5,0.,1.),3.);
  vec3 c = mix(vec3(.004,.006,.014), ca, smoothstep(.25,.85,f));
  c = mix(c, cb, smoothstep(.55,.95,r.x)*.55);
  c += vec3(.95,.42,.2)*vein*.42*smoothstep(.45,.8,q.y);
  o = vec4(c*k*smoothstep(1.25,.15,length((uv-.5)*vec2(1.5,1.7))),1);
}""")

TUNNEL = prog(NOISE + """
uniform sampler2D atlas; uniform float t, fly, k, mixc, pupil;
void main(){
  vec2 p = uv*vec2(2160,3840) - vec2(1080,1920); float r = length(p)+1e-3; float a = atan(p.y,p.x);
  float z = log(r/pupil)*5.2 - fly; float ring = floor(z); float fr = fract(z);
  float n = 46.; float dirn = mod(ring,2.)<1. ? 1. : -1.;
  float aa = (a/6.2831853 + .5)*n + dirn*t*(.5+.5*h21(vec2(ring,3.)))*2.0 + h21(vec2(ring,7.))*n;
  float sec = mod(floor(aa), n); float fa = fract(aa);
  float id = floor(h21(vec2(ring*13.1+sec, floor(t*3.+h21(vec2(sec,ring))*7.)*.0+sec*.37+ring))*64.);
  if(h21(vec2(sec*1.7, ring+floor(t*4.+h21(vec2(ring,sec))*9.))) > .93) id = floor(h21(vec2(floor(t*9.),sec+ring))*64.);
  vec2 cell = vec2(fa, 1.-fr);
  vec2 g = (cell-.5)*vec2(1.15,1.25)+.5;
  float cellpx = r*6.2831853/n;
  float lod = clamp(log2(128./max(cellpx,4.)),0.,5.);
  float s = 0.;
  if(all(greaterThan(g,vec2(0))) && all(lessThan(g,vec2(1))))
    s = textureLod(atlas, (vec2(mod(id,8.), floor(id/8.)) + g)/8., lod).r;
  float lit = .10 + .9*pow(h21(vec2(ring*3.7, sec*1.3)),5.);
  lit += 1.4*pow(max(0., sin(a*3. - t*2.2 + ring*.55)),18.);
  float fade = smoothstep(.0,1.2,log(r/pupil)*5.2) * smoothstep(2300.,700.,r);
  vec3 warm = vec3(1.,.55,.3), cold = vec3(.28,.55,.9);
  vec3 col = mix(warm, cold, clamp(mixc + .45*sin(ring*.6+a),0.,1.));
  vec3 c = col*s*lit*fade*1.25;
  float rim = exp(-abs(r-pupil)/22.) ; float halo = exp(-max(r-pupil,0.)/260.)*step(pupil,r);
  c += mix(warm,cold,mixc)*(rim*.75 + halo*.16);
  c += vec3(.012,.014,.03)*smoothstep(1900.,300.,r)*step(pupil,r);
  o = vec4(c*k,1);
}""")

IMG = (ctx.program(vertex_shader="""#version 330
in vec2 p; out vec2 uv; uniform vec2 pos, size; uniform float ang;
void main(){ uv = p*.5+.5; vec2 q = p*.5*size; float c=cos(ang), s=sin(ang); q = vec2(c*q.x - s*q.y, s*q.x + c*q.y);
  gl_Position = vec4((pos+q)/vec2(2160,3840)*2.-1.,0,1); }""",
                   fragment_shader="""#version 330
in vec2 uv; out vec4 o; uniform sampler2D tex; uniform float a, blur; uniform vec3 col; uniform int addm;
void main(){ float m = texture(tex,uv,blur).r*a; o = addm==1 ? vec4(col*m,1) : vec4(col,m); }"""), None)
IMG = (IMG[0], ctx.vertex_array(IMG[0], [(quad, '2f', 'p')]))

FILM = prog(NOISE + """
uniform sampler2D tex; uniform float zoom, split, k, spot; uniform vec2 center, blur, shift; uniform vec2 ts;
vec3 cubic(vec2 q){                     // Catmull-Rom
  vec2 x = q*ts-.5, i=floor(x), f=x-i;
  vec2 w0=f*(-.5+f*(1.-.5*f)), w1=1.+f*f*(-2.5+1.5*f), w2=f*(.5+f*(2.-1.5*f)), w3=f*f*(-.5+.5*f);
  vec2 w12=w1+w2, t12=(i+.5+w2/w12)/ts, t0=(i-.5)/ts, t3=(i+2.5)/ts;
  vec3 c = texture(tex,vec2(t0.x,t0.y)).rgb*w0.x*w0.y + texture(tex,vec2(t12.x,t0.y)).rgb*w12.x*w0.y + texture(tex,vec2(t3.x,t0.y)).rgb*w3.x*w0.y
   + texture(tex,vec2(t0.x,t12.y)).rgb*w0.x*w12.y + texture(tex,vec2(t12.x,t12.y)).rgb*w12.x*w12.y + texture(tex,vec2(t3.x,t12.y)).rgb*w3.x*w12.y
   + texture(tex,vec2(t0.x,t3.y)).rgb*w0.x*w3.y + texture(tex,vec2(t12.x,t3.y)).rgb*w12.x*w3.y + texture(tex,vec2(t3.x,t3.y)).rgb*w3.x*w3.y;
  return clamp(c,0.,1.);
}
void main(){
  vec2 q = (uv-center)/zoom + center + shift; vec3 c = vec3(0);
  bool mb = length(blur) > .001;
  if(mb){ for(int i=0;i<14;i++){ float f=float(i)/13.-.5; vec2 z = (q-center)*(1.+f*blur.y)+center + vec2(f*blur.x,0.); c += texture(tex,z).rgb; } c/=14.; }
  else {
    c = cubic(q);
    vec3 n = (texture(tex,q+vec2(1.2,0)/ts).rgb+texture(tex,q-vec2(1.2,0)/ts).rgb+texture(tex,q+vec2(0,1.2)/ts).rgb+texture(tex,q-vec2(0,1.2)/ts).rgb)*.25;
    c = clamp(c + (c-n)*.55, 0., 1.);
  }
  if(split>0.){ vec2 d = (uv-.5)*split; c.r = texture(tex,q+d).r; c.b = texture(tex,q-d).b; }
  // тёмный киношный цвет
  c = pow(c, vec3(2.2));
  float l = dot(c, vec3(.2126,.7152,.0722));
  c = mix(vec3(l), c, .92);
  c = pow(c, vec3(1.38))*.56;
  c = c/(1.+max(l-.35,0.)*.9);
  c = c*mix(vec3(.62,.82,1.22), vec3(1.14,.96,.80), smoothstep(.02,.45,l));
  float d = length((uv-center)*vec2(1.25,1.0));
  c *= mix(1.-spot, 1.12, smoothstep(.62,.06,d));
  o = vec4(pow(c,vec3(1./2.2))*k,1);
}""")

BRIGHT = prog("""uniform sampler2D tex; uniform vec2 px;
void main(){ vec3 c=vec3(0); for(int x=0;x<2;x++) for(int y=0;y<2;y++) c+=texture(tex,uv+(vec2(x,y)-.5)*px).rgb; c*=.25;
  float l=max(c.r,max(c.g,c.b)); o=vec4(c*smoothstep(.42,.95,l),1); }""")
BLUR = prog("""uniform sampler2D tex; uniform vec2 d;
void main(){ vec3 c=texture(tex,uv).rgb*.227;
  float w[4]=float[](.194,.121,.054,.016);
  for(int i=1;i<5;i++) c+=(texture(tex,uv+d*float(i)).rgb+texture(tex,uv-d*float(i)).rgb)*w[i-1];
  o=vec4(c,1); }""")
POST = prog(NOISE + """
uniform sampler2D tex, b1, b2; uniform float t, ca, flash, fade, bloomk, zoom; uniform vec2 shake; uniform vec3 fcol;
void main(){
  vec2 q = (uv-.5)/zoom + .5 + shake;
  vec2 d = (q-.5)*(ca + .0012);
  vec3 c = vec3(texture(tex,q+d).r, texture(tex,q).g, texture(tex,q-d).b);
  vec3 bl = texture(b1,q).rgb*.55 + texture(b2,q).rgb*.75;
  float fl = 0.; for(int i=-8;i<=8;i++) fl += texture(b2, q+vec2(float(i)*.028,0)).b*(1.-abs(float(i))/9.);
  c += bl*bloomk + vec3(.18,.36,1.)*fl*.012*bloomk;
  c = c/(1.+max(c-.75,0.)*.9);
  c *= mix(.42, 1., smoothstep(1.02,.28,length((uv-.5)*vec2(1.25,1.18))));
  c = mix(c, c*c*(3.-2.*c), .22);
  c += vec3(.004,.006,.012)*(1.-c);
  c += fcol*flash*(1.-.45*length(uv-.5));
  float g = h21(uv*vec2(2160,3840)*.5 + floor(t*30.)*17.31) - .5;
  c += g*.028*(1.-.5*c);
  o = vec4(clamp(c*fade,0.,1.),1);
}""")

# частицы: позиции в пикселях кадра
PTS = ctx.program(vertex_shader="""#version 330
in vec2 p; in float s; in vec3 c; out vec3 col;
void main(){ gl_Position = vec4(p/vec2(2160,3840)*2.-1.,0,1); gl_PointSize = s; col=c; }""",
                  fragment_shader="""#version 330
in vec3 col; out vec4 o;
void main(){ vec2 q = gl_PointCoord*2.-1.; float d = dot(q,q); if(d>1.) discard; o = vec4(col*exp(-d*3.2),1); }""")
pbuf = ctx.buffer(reserve=120000 * 24)
pvao = ctx.vertex_array(PTS, [(pbuf, '2f 1f 3f', 'p', 's', 'c')])
lbuf = ctx.buffer(reserve=60000 * 20)
LINE = ctx.program(vertex_shader="""#version 330
in vec2 p; in vec3 c; out vec3 col; void main(){ gl_Position = vec4(p/vec2(2160,3840)*2.-1.,0,1); col=c; }""",
                   fragment_shader="#version 330\nin vec3 col; out vec4 o; void main(){ o=vec4(col,1); }")
lvao = ctx.vertex_array(LINE, [(lbuf, '2f 3f', 'p', 'c')])


def points(pos, size, col):
    if not len(pos):
        return
    d = np.empty((len(pos), 6), 'f4'); d[:, :2] = pos; d[:, 2] = size; d[:, 3:] = col
    pbuf.write(d.tobytes()); hdr.use()
    ctx.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE); ctx.blend_func = (moderngl.ONE, moderngl.ONE)
    pvao.render(moderngl.POINTS, vertices=len(pos))


def lines(a, c_, col):
    if not len(a):
        return
    n = len(a); d = np.empty((n * 6, 5), 'f4')
    for j, off in enumerate((0., 1.2, 2.4)):
        d[j * 2 * n:(j * 2 + 1) * n, :2] = a + off; d[(j * 2 + 1) * n:(j * 2 + 2) * n, :2] = c_ + off
    d = np.empty((n * 6, 5), 'f4')
    for j, off in enumerate((0., 1.1, 2.2)):
        s = d[j * 2 * n:(j * 2 + 2) * n]
        s[0::2, :2] = a + off; s[1::2, :2] = c_ + off; s[0::2, 2:] = col; s[1::2, 2:] = col
    lbuf.write(d.tobytes()); hdr.use()
    ctx.enable(moderngl.BLEND); ctx.blend_func = (moderngl.ONE, moderngl.ONE)
    lvao.render(moderngl.LINES, vertices=len(d))


# ---------------------------------------------------------------- текст
def font(name, size):
    return ImageFont.truetype(os.path.join(ROOT, 'fonts', name + '.ttf'), size)


_tc = {}


def text_tex(s, fn, size, spacing=0):
    key = (s, fn, size, spacing)
    if key not in _tc:
        f = font(fn, size)
        wid = int(sum(f.getlength(ch) for ch in s) + spacing * max(0, len(s) - 1)) if spacing else int(f.getlength(s))
        im = Image.new('L', (max(4, wid + size), int(size * 1.6)), 0); d = ImageDraw.Draw(im)
        if spacing:
            x = size / 2
            for ch in s:
                d.text((x, size * 1.1), ch, font=f, fill=255, anchor='ls'); x += f.getlength(ch) + spacing
        else:
            d.text((size / 2, size * 1.1), s, font=f, fill=255, anchor='ls')
        t = ctx.texture(im.size, 1, im.tobytes(), alignment=1); t.build_mipmaps()
        t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.repeat_x = t.repeat_y = False
        _tc[key] = (t, im.size)
    return _tc[key]


def text(s, fn, size, x, y, a=1., col=(1, 1, 1), scale=1., glow=0., spacing=0, align='c', blur=0., shadow=0.):
    """(x, y) — центр строки (align='l' — левый край)."""
    if a <= .003 or not s:
        return 0
    t, (w, h) = text_tex(s, fn, size, spacing)
    if align == 'l':
        x = x + (w / 2 - size / 2) * scale
    pos = (x, y)
    if shadow > 0:
        for bl in (5.5, 4.0):
            draw(IMG, hdr, 'alpha', tex=t, pos=pos, size=(w * scale, h * scale), ang=0., a=min(1., a * shadow * 2.2), col=(0, 0, 0), addm=0, blur=bl)
    if glow > 0:
        draw(IMG, hdr, 'add', tex=t, pos=pos, size=(w * scale, h * scale), ang=0., a=a * glow * .55, col=col, addm=1, blur=4.5)
    draw(IMG, hdr, 'alpha', tex=t, pos=pos, size=(w * scale, h * scale), ang=0., a=a, col=col, addm=0, blur=blur)
    return (w - size) * scale


def make_atlas():
    chars = 'абвгдежзиклмнопрстуфхцчшщыэюяABCDEFGHKMNRSTXYZ0123456789{}[]<>=+*/;#'
    rnd = random.Random(5); pick = rnd.sample(chars, 64)
    im = Image.new('L', (1024, 1024), 0); d = ImageDraw.Draw(im); f = font('mono_b', 96)
    for i, ch in enumerate(pick):
        d.text((i % 8 * 128 + 64, i // 8 * 128 + 66), ch, font=f, fill=255, anchor='mm')
    t = ctx.texture(im.size, 1, im.tobytes(), alignment=1); t.build_mipmaps()
    t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
    return t


ATLAS = make_atlas()

# ---------------------------------------------------------------- кадры фильмов: плавное замедление
_img, _flow = {}, {}
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)


def load(sc, i):
    if (sc, i) not in _img:
        if len(_img) > 12:
            _img.clear(); _flow.clear()
        im = cv2.imread(os.path.join(FRAMES, sc, f'{i:05d}.jpg'))
        _img[sc, i] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return _img[sc, i]


def interp(sc, pos):
    """Промежуточный кадр по оптическому потоку."""
    i = int(math.floor(pos)); f = pos - i
    A = load(sc, i)
    if f < .03:
        return A
    B = load(sc, i + 1)
    h, w = A.shape[:2]
    if (sc, i) not in _flow:
        sa = cv2.resize(cv2.cvtColor(A, cv2.COLOR_RGB2GRAY), (w // 2, h // 2)); sb = cv2.resize(cv2.cvtColor(B, cv2.COLOR_RGB2GRAY), (w // 2, h // 2))
        up = lambda fl: cv2.resize(fl, (w, h)) * 2
        _flow[sc, i] = (up(DIS.calc(sa, sb, None)), up(DIS.calc(sb, sa, None)))
    fab, fba = _flow[sc, i]
    xx, yy = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4'))
    wa = cv2.remap(A, xx - fab[..., 0] * f, yy - fab[..., 1] * f, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(B, xx - fba[..., 0] * (1 - f), yy - fba[..., 1] * (1 - f), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(wa, 1 - f, wb, f, 0)


_ft = {}


def film_tex(a):
    size = (a.shape[1], a.shape[0])
    if size not in _ft:
        _ft[size] = ctx.texture(size, 3, alignment=1); _ft[size].repeat_x = _ft[size].repeat_y = False
    _ft[size].write(np.ascontiguousarray(a).tobytes())
    return _ft[size]


def ramp(u):
    """Велосити-кривая: рывок в начале, замедление, разгон перед склейкой."""
    F = lambda x: x + 2.6 / 9 * (1 - math.exp(-9 * x)) + 1.6 / 12 * (math.exp(-12 * (1 - x)) - math.exp(-12))
    return F(u) / F(1)


# ---------------------------------------------------------------- секции
def sec_type(t):
    """Строка запроса печатается, камера отъезжает от курсора."""
    q = '> сделай эдит себе'
    n = int(clamp((t - .12) / (b(4.6) - .12)) * len(q) + .5)
    s = q[:n]
    f = font('mono', 150)
    full = f.getlength(q); x0 = 1080 - full / 2
    cx = x0 + f.getlength(s) + 50
    z = 2.7 - 1.7 * ease(t, b(2.4), b(5.6))
    foc = cx * (1 - ease(t, b(2.4), b(5.6))) + 1080 * ease(t, b(2.4), b(5.6))
    X = lambda x: 1080 + (x - foc) * z
    Y = lambda y: 1920 + (y - 1760) * z
    out = 1 - ease(t, b(7.3), b(8))
    if s:
        text(s, 'mono', 150, X(x0), Y(1760), a=out, col=(.86, .86, .9), scale=z, glow=.35, align='l')
    if (int(t / (b(1) / 1.0)) % 2 == 0 or n < len(q)) and t < b(6):
        points([[X(cx + 8), Y(1760 + k)] for k in range(-62, 70, 6)], 30 * z, (.55, .42, .36))
    if t > b(5):
        a = ease(t, b(5), b(5.5)) * out
        draw(SPARK, hdr, 'add', c=(X(x0 + 55), Y(2040)), R=55. * z, rot=t * 2.4, grow=1., k=a * .9, glowk=.7, col=CORAL)
        text('думаю' + '.' * (1 + int(t * 6) % 3), 'mono', 112, X(x0 + 160), Y(2040), a=a, col=CORAL, scale=z, align='l')
    return dict(bloomk=.8)


def sec_ignite(t):
    u = (t - b(IGNITE)) / b(READ - IGNITE)
    cx, cy = 1080, 1920
    g = eo(u * 1.25)
    R = 90 + 430 * g + 1900 * clamp((u - .8) / .2) ** 3
    rng = np.random.default_rng(3); n = 2600
    ang = rng.uniform(0, 6.283, n); rad = rng.uniform(.2, 1.0, n); sp = rng.uniform(.6, 1.4, n)
    rr = (1 - (u * sp) % 1.0) * 1900 * rad + R * .25
    pos = np.stack([cx + np.cos(ang + u * 1.5) * rr, cy + np.sin(ang + u * 1.5) * rr], 1)
    points(pos, rng.uniform(4, 15, n), np.outer(rng.uniform(.1, .7, n) * clamp(u * 2), (1, .55, .35)))
    draw(SPARK, hdr, 'add', c=(cx, cy), R=float(R), rot=.4 + u * u * 2.2, grow=float(g), k=.9, glowk=.55 + u, col=CORAL)
    return dict(bloomk=.9 + u, flash=clamp((u - .86) / .14) * .55, ca=.02 * u ** 3, shake=u ** 4 * .006)


def sec_read(t):
    s = t - b(READ); u = s / b(THINK - READ)
    beat = (s % b(2)) / b(2)
    fly = s * 1.1 + 3.2 * eo(s / b(3))
    pupil = 330 + 130 * eo(s / .5) * 0 + 40 * math.exp(-beat * 6) + 1700 * clamp((u - .88) / .12) ** 3
    mixc = ease(s, b(3.6), b(4.6))
    draw(TUNNEL, hdr, atlas=ATLAS, t=s, fly=fly, k=1., mixc=mixc, pupil=float(pupil))
    a = ease(s, b(1), b(2)) * (1 - ease(u, .82, .92))
    text('читаю', 'serif_i', 230, 1080, 1900, a=a, col=(.95, .9, .86), glow=.45, scale=1 + .06 * u)
    text('букву за буквой', 'mono', 70, 1080, 2100, a=a * .8 * ease(s, b(3), b(4)), col=(.8, .78, .8))
    return dict(bloomk=.95, flash=.45 * math.exp(-s * 9), ca=.018 * math.exp(-s * 6) + .012 * clamp((u - .85) / .15),
                shake=.008 * math.exp(-s * 7), zoom=1 + .03 * math.exp(-beat * 7))


_stars = None


def sec_think(t):
    global _stars
    s = t - b(THINK); u = s / b(MAKE - THINK)
    draw(INK, half, t=s * .9 + 4., k=1.9, ca=(.04, .1, .24), cb=(.2, .05, .2))
    draw(COPY, hdr, tex=half_t, k=1.)
    if _stars is None:
        r = np.random.default_rng(11)
        _stars = (r.uniform([-200, 300], [2360, 3500], (170, 2)), r.uniform(.25, 1., 170), r.uniform(-1, 1, (170, 2)))
    P, depth, vel = _stars
    zoom = 1 + .22 * u
    pos = (P + vel * s * 38 - (1080, 1920)) * (zoom ** depth[:, None] * 1.0) + (1080, 1920)
    d2 = ((pos[:, None] - pos[None]) ** 2).sum(-1)
    i, j = np.nonzero(np.triu(d2 < 300 ** 2, 1))
    grow = ease(s, .1, b(4))
    keep = ((i * 7 + j * 13) % 100) / 100 < grow
    i, j = i[keep], j[keep]
    w = (1 - np.sqrt(d2[i, j]) / 300)[:, None] * np.array((.5, .42, .55)) * (.5 + .5 * depth[i])[:, None]
    pulse = ((i * 0.137 + s * 1.6) % 1.0)
    w = w * (.35 + 1.3 * np.exp(-((pulse - .5) ** 2) * 40))[:, None]
    lines(pos[i], pos[j], w)
    points(pos, 14 + 30 * depth, np.outer(depth * .8, (1., .72, .55)))
    sig = pos[i] + (pos[j] - pos[i]) * ((s * 1.3 + i * .31) % 1.0)[:, None]
    points(sig[::3], 18, (.8, .5, .3))
    a = ease(s, b(.8), b(2)) * (1 - ease(u, .9, 1.))
    text('думаю', 'serif_i', 300, 1080, 1860, a=a, col=(.95, .91, .9), glow=.4, scale=1 + .08 * u)
    text('прежде чем ответить', 'mono', 70, 1080, 2100, a=a * .8 * ease(s, b(3), b(4)), col=(.8, .78, .85))
    return dict(bloomk=1.0, flash=.35 * math.exp(-s * 8), ca=.014 * math.exp(-s * 6), zoom=1 + .02 * u)


def sec_make(t):
    acc = MAKE
    for n, (sc, f0, f1, beats, center, trans) in enumerate(SHOTS):
        if t < b(acc + beats) or n == len(SHOTS) - 1:
            break
        acc += beats
    s = t - b(acc); D = b(beats); u = clamp(s / D)
    pos = f0 + (f1 - f0) * ramp(u)
    ftex = film_tex(interp(sc, min(pos, f1 - .001)))
    zoom = 1.05 + .075 * u + .16 * math.exp(-s * 11)
    blur = (0., 0.)
    inb = math.exp(-s * 17); outb = math.exp(-(D - s) * 22)
    if trans == 'zoom':
        blur = (0., .34 * inb)
    elif trans == 'whip':
        blur = (.42 * inb, 0.)
    nxt = SHOTS[n + 1][5] if n + 1 < len(SHOTS) else None
    if nxt == 'whip':
        blur = (blur[0] - .30 * outb, blur[1]); shift = (.09 * outb - (.07 * inb if trans == 'whip' else 0), 0.)
    else:
        shift = (-.07 * inb, 0.) if trans == 'whip' else (0., 0.)
    if nxt == 'zoom':
        blur = (blur[0], blur[1] + .2 * outb); zoom += .12 * outb
    draw(FILM, hdr, tex=ftex, zoom=zoom, split=.012 * math.exp(-s * 9), k=1., spot=.52, center=center, blur=blur, shift=shift, ts=tuple(map(float, ftex.size)))
    # пылинки и тёплый засвет
    r = np.random.default_rng(21); m = 260
    p = r.uniform([0, 0], [W, H], (m, 2)); p[:, 1] -= (t * r.uniform(30, 140, m)) % H; p[:, 1] %= H; p[:, 0] += np.sin(t * 1.3 + p[:, 1] * .004) * 40
    big = r.uniform(0, 1, m) ** 6
    points(p, 6 + 80 * big, np.outer((.30 - .24 * big) * (.4 + .6 * np.abs(np.sin(t * 2 + np.arange(m)))), (1., .68, .42)))
    leak = math.exp(-((s - .12) ** 2) * 60) if trans == 'flash' else 0.
    if leak > .02:
        points([[W * 1.0, H * .18]], 1000, tuple(np.array((.5, .2, .06)) * leak))
        points([[W * .94, H * .24]], 700, tuple(np.array((.55, .28, .1)) * leak))
    whole = t - b(MAKE)
    a = ease(whole, b(.3), b(1.2)) * (1 - ease(whole, b(5), b(6)))
    text('создаю', 'serif_i', 250, 1080, 2860, a=a, col=(.97, .93, .88), glow=.4, shadow=.9, scale=1 + .05 * clamp(whole / b(6)))
    a2 = ease(whole, b(6), b(7)) * (1 - ease(whole, b(12), b(13)))
    text('7 719 кадров · только код', 'mono', 76, 1080, 2930, a=a2 * .95, col=(.95, .91, .87), glow=.25, shadow=1.)
    fl = math.exp(-s * 13) * (.42 if trans == 'flash' else .12)
    return dict(bloomk=.75, flash=fl, ca=.02 * inb, shake=.01 * math.exp(-s * 12), fcol=(1., .82, .66))


_word = None


def word_points():
    global _word
    if _word is None:
        f = font('serif', 560); im = Image.new('L', (W, 900), 0)
        ImageDraw.Draw(im).text((1080, 450), NAME, font=f, fill=255, anchor='mm')
        ys, xs = np.nonzero(np.array(im) > 140)
        r = np.random.default_rng(8); k = r.choice(len(xs), min(26000, len(xs)), replace=False)
        tgt = np.stack([xs[k], ys[k] + 1800 - 450], 1).astype('f4') + r.uniform(-.5, .5, (len(k), 2))
        ang = r.uniform(0, 6.283, len(k)); rad = r.uniform(300, 2600, len(k)) ** 1.0
        src = np.stack([1080 + np.cos(ang) * rad, 1900 + np.sin(ang) * rad * 1.4], 1)
        _word = (tgt, src, r.uniform(0, 1, len(k)), r)
    return _word


def sec_end(t):
    s = t - b(END); tail = b(TOTAL_BEATS) - t
    tgt, src, rnd, _ = word_points()
    draw(INK, half, t=s * .4 + 9., k=.22, ca=(.05, .05, .14), cb=(.12, .03, .08))
    draw(COPY, hdr, tex=half_t, k=1.)
    k = np.clip((s - rnd * .35) / b(2.6), 0, 1); k = 1 - (1 - k) ** 4
    swirl = (1 - k) * 2.2
    d = src - (1080, 1900); cs, sn = np.cos(swirl), np.sin(swirl)
    d = np.stack([d[:, 0] * cs - d[:, 1] * sn, d[:, 0] * sn + d[:, 1] * cs], 1) + (1080, 1900)
    pos = d * (1 - k[:, None]) + tgt * k[:, None]
    solid = ease(s, b(2.6), b(3.6))
    col = np.outer(.25 + .55 * rnd, (1., .78, .62)) * (1 - .9 * solid) * (.55 + .45 * (1 - k))[:, None]
    points(pos, 5 + 9 * rnd, col * .55)
    text(NAME, 'serif', 560, 1080, 1800, a=solid, col=(.95, .91, .87), glow=.35, scale=1 + .02 * s)
    draw(SPARK, hdr, 'add', c=(1080, 1150), R=210., rot=s * .5, grow=ease(s, b(1), b(3)), k=.85 * ease(s, b(1), b(2)), glowk=.8, col=CORAL)
    if SUB:
        text(SUB.upper(), 'thin', 92, 1080, 2170, a=ease(s, b(3), b(4)), col=(.82, .76, .74), spacing=30)
    q = '> это я'
    n = int(clamp((s - b(4)) / b(1.6)) * len(q) + .5)
    f = font('mono', 84); x0 = 1080 - f.getlength(q) / 2
    if n:
        text(q[:n], 'mono', 84, x0, 2620, a=.9, col=(.78, .74, .76), align='l', glow=.25)
    if s > b(3.8) and int(s / (b(1) * .9)) % 2 == 0:
        points([[x0 + f.getlength(q[:n]) + 30, 2620 + k_] for k_ in range(-32, 36, 5)], 18, (.6, .34, .24))
    return dict(bloomk=.9, flash=.5 * math.exp(-s * 8), fade=ease(tail, 0., b(1.6)), zoom=1 + .025 * clamp(s / b(8)),
                ca=.02 * math.exp(-s * 6), shake=.009 * math.exp(-s * 8))


def frame(i):
    t = i / FPS
    hdr.use(); hdr.clear(0, 0, 0, 1)
    fn = sec_type if t < b(IGNITE) else sec_ignite if t < b(READ) else sec_read if t < b(THINK) else \
        sec_think if t < b(MAKE) else sec_make if t < b(END) else sec_end
    u = fn(t)
    draw(BRIGHT, q1, tex=hdr_t, px=(2 / W, 2 / H))
    draw(BLUR, q2, tex=q1t, d=(6 / W * 1.4, 0.)); draw(BLUR, q1, tex=q2t, d=(0., 6 / H * 1.4))
    draw(BLUR, e1, tex=q1t, d=(16 / W * 1.6, 0.)); draw(BLUR, e2, tex=e1t, d=(0., 16 / H * 1.6))
    draw(BLUR, e1, tex=e2t, d=(28 / W * 1.6, 0.)); draw(BLUR, e2, tex=e1t, d=(0., 28 / H * 1.6))
    sh = u.get('shake', 0.)
    rnd = random.Random(i)
    draw(POST, out8, tex=hdr_t, b1=q1t, b2=e2t, t=t, ca=u.get('ca', 0.), flash=u.get('flash', 0.), fade=u.get('fade', 1.),
         bloomk=u.get('bloomk', .8), zoom=u.get('zoom', 1.) * (1 + 2 * sh), shake=(rnd.uniform(-sh, sh), rnd.uniform(-sh, sh)),
         fcol=u.get('fcol', (1., .72, .55)))
    return out8.read(components=3, alignment=1)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--stills'); p.add_argument('--range', nargs=2, type=int); p.add_argument('--o', default='video.mp4')
    a = p.parse_args(); os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    if a.stills:
        for x in a.stills.split(','):
            im = Image.frombytes('RGB', (W, H), frame(round(float(x) * FPS)))
            im.save(os.path.join(ROOT, 'out', f'st_{float(x):05.2f}.jpg'), quality=92)
    else:
        n0, n1 = a.range or (0, round(DUR * FPS))
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', os.path.join(ROOT, 'out', a.o)], stdin=subprocess.PIPE)
        for i in range(n0, n1):
            ff.stdin.write(frame(i))
            if i % 60 == 0:
                print('кадр', i, flush=True)
        ff.stdin.close(); ff.wait()
        print('готово')
