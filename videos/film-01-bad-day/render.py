"""Рендер кадров сцены. Пример: python render.py s1 --res 720x1280 --spp 12
   --part 0/3 — каждый третий кадр (для параллельных процессов); готовые кадры пропускаются."""
import argparse, os, sys, time
p = argparse.ArgumentParser(); p.add_argument('scene'); p.add_argument('--res', default='720x1280'); p.add_argument('--spp', type=int, default=12); p.add_argument('--part', default='0/1'); p.add_argument('--every', type=int, default=1); p.add_argument('--times', default=''); p.add_argument('--out', default=''); p.add_argument('--threads', type=int, default=0); p.add_argument('--offset', type=int, default=0)
a = p.parse_args(); ROOT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ROOT)
if a.scene.startswith('e'): os.environ['EP'] = '1'
from film.core import *
from film import cues
import importlib
reset_scene(); w, h = map(int, a.res.split('x')); setup_render(w, h, a.spp); sc = bpy.context.scene
if a.threads: sc.render.threads_mode = 'FIXED'; sc.render.threads = a.threads
mod = importlib.import_module('film.scenes.ep' if a.scene.startswith('e') else 'film.scenes.part1' if a.scene in ('s0', 's1', 's2', 's3') else 'film.scenes.part2'); t0 = time.time(); S_ = getattr(mod, a.scene.upper())(); print('build', round(time.time() - t0, 1), flush=True)
if a.scene in ('s4', 's8'): fast_gi()
if a.scene.startswith('e'): fast_gi(3.5)
out = a.out or f'{ROOT}/out/frames/{a.scene}'; os.makedirs(out, exist_ok=True); k, n = map(int, a.part.split('/'))
fr = [round(float(x) * FPS) for x in a.times.split(',')] if a.times else list(range(a.offset, round(cues.DUR[a.scene] * FPS), a.every))
def sun(fn):
    """Где на экране солнце — нужно монтажу для ореола и лучей."""
    b = getattr(getattr(S_, 'S', None), 'sunball', None)
    if a.scene != 's8' or b is None: return
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update(); q = world_to_camera_view(sc, sc.camera, b.location)
    if q.z > 0 and -.3 < q.x < 1.3 and -.3 < q.y < 1.3: open(fn[:-4] + '.sun', 'w').write(f'{q.x:.5f} {q.y:.5f}')
for f in fr[k::n]:
    fn = f'{out}/{f:05d}.jpg'
    if os.path.exists(fn) and not a.times: continue
    t0 = time.time(); (S_.pose if hasattr(S_, "pose") else S_.at)(f / FPS); t1 = time.time(); sun(fn); sc.cycles.seed = 7; sc.render.filepath = fn + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.jpg', fn); print(a.scene, f, 'set', round(t1 - t0, 2), 'render', round(time.time() - t1, 2), flush=True)
