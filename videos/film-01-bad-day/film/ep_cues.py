"""Серия «Один день. Две истории. Одна встреча»: порядок сцен, реплики и смех (тайминги — из разметки озвучки)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _lines(f):
    w = json.load(open(f'{ROOT}/audio/voice/{f}.words.json', encoding='utf8')); out, cur, skip = [], [], False
    for q in w + [{'text': '[long', 'start': 0, 'end': 0}]:
        t = q['text']
        if t.startswith('[long'): 
            if cur: out.append((round(max(0, cur[0]['start'] - .08), 2), round(cur[-1]['end'] + .12, 2))); cur = []
        if t.startswith('['): skip = not t.endswith(']'); continue
        if skip: skip = not t.endswith(']'); continue
        cur.append(q)
    return out
H, G, F, K, W = (_lines(f) for f in ('s_hero', 's_girl', 's_friend', 's_florist', 's_waiter'))
assert (len(H), len(G), len(F), len(K), len(W)) == (13, 13, 5, 2, 3), (len(H), len(G), len(F), len(K), len(W))

SOFT = ('m1', 'e_r2', 'e_end')                  # вместо перелистывания — мягкий наплыв
ORDER = ['e_book', 'm1', 'm2', 'e_break', 'm3', 'e_wake', 'e_wash', 'e_dress', 'e_tea', 'e_shop', 'e_cafe', 'e_ready', 'e_go', 'e_r1', 'e_r2', 'e_end']
CLIPS = {'m1': ('s1', 2.35), 'm2': ('s2', 2.0), 'm3': ('s3', 4.45)}          # куски его утра из первого фильма
DUR = dict(e_book=5.2, m1=12.45, m2=5.7, e_break=11.0, m3=10.95, e_wake=14.0, e_wash=5.0, e_dress=6.0, e_tea=6.5, e_shop=28.0, e_cafe=33.0, e_ready=8.0, e_go=8.0, e_r1=25.5, e_r2=35.0, e_end=11.0)

def V_(sc, t, f, L, i, who, sub): a, b = L[i]; return (sc, t, f, a, b, who, sub)
h = lambda sc, t, i, s: V_(sc, t, 's_hero', H, i, 'hero', s); g = lambda sc, t, i, s: V_(sc, t, 's_girl', G, i, 'girl', s)
f = lambda sc, t, i, s: V_(sc, t, 's_friend', F, i, 'friend', s); k = lambda sc, t, i, s: V_(sc, t, 's_florist', K, i, 'florist', s); w = lambda sc, t, i, s: V_(sc, t, 's_waiter', W, i, 'waiter', s)
VOICE = [
    ('m1', 3.7 - 2.35, 'hero1', .80, 3.60, 'hero', 'М-м-м… ещё пять минуточек…'),
    ('m1', 9.00 - 2.35, 'hero1', 4.20, 5.35, 'hero', 'А-а-ай!..'),
    ('m1', 11.95 - 2.35, 'hero1', 5.70, 8.40, 'hero', 'Отлично. Просто отлично.'),
    h('e_break', 2.9, 0, 'Кот в кофеварке… ха-ха-ха!'), h('e_break', 7.2, 1, 'Доброе утро. В семь в «Лаванде»?'),
    ('m3', 13.15 - 4.45, 'hero1', 14.26, 15.26, 'hero', 'Ключи!'),
    g('e_wake', 6.0, 0, 'М-м… доброе утро.'), g('e_wake', 10.2, 1, 'В семь… конечно, в семь.'),
    g('e_dress', .7, 2, 'Голубое или розовое?'), g('e_dress', 3.6, 3, 'Пусть будет розовое.'),
    h('e_shop', 6.2, 2, 'Мне нужны цветы. Самые красивые!'), k('e_shop', 9.4, 0, 'Для особенного человека?'), h('e_shop', 11.5, 3, 'Для девушки, которая не боится мокрых.'), k('e_shop', 15.0, 1, 'Хо-хо! Тогда берите пионы!'), h('e_shop', 23.4, 4, 'Есть! Сухой!'),
    f('e_cafe', 1.0, 0, 'Ну, рассказывай! Какой он?'), g('e_cafe', 3.9, 4, 'Добрый… смешной… и вечно мокрый.'), f('e_cafe', 7.7, 1, 'Мокрый?!'), g('e_cafe', 9.2, 5, 'Он при мне облился кофе!'), f('e_cafe', 14.6, 3, 'Тогда подари ему салфетки!'), g('e_cafe', 26.6, 6, 'Смотри, какие цветы!'),
    h('e_ready', 1.6, 5, 'Спокойно. Главное — ничего не пролить.'), g('e_go', 2.2, 7, 'Я уже выхожу… ой, волнуюсь.'),
    h('e_r1', 4.0, 6, 'Без пяти семь…'), g('e_r1', 11.6, 8, 'Привет!'), h('e_r1', 13.0, 7, 'Привет… ты очень красивая.'), g('e_r1', 16.6, 9, 'Спасибо. Это мне?'), h('e_r1', 18.8, 8, 'Это пионы. Сухие, я проверял.'),
    w('e_r2', 1.0, 0, 'Добрый вечер! Вот ваше меню.'), w('e_r2', 4.4, 1, 'Ваш лимонад. Осторожно, полный.'), h('e_r2', 7.4, 9, 'Нет-нет, поставьте подальше!'),
    g('e_r2', 11.6, 10, 'Ну, как прошёл твой день?'), h('e_r2', 13.8, 10, 'Я сегодня перепрыгнул лужу. Это рекорд.'), g('e_r2', 18.8, 11, 'А я рассказывала о тебе подруге.'),
    h('e_r2', 21.4, 11, 'И что ты про меня сказала?'), g('e_r2', 24.0, 12, 'Что ты мне очень нравишься.'), h('e_r2', 27.0, 12, 'Ты мне тоже. Очень.'), w('e_r2', 30.0, 2, 'Ваша паста. Приятного вечера!'),
]
LAUGH = [
    ('e_break', 4.55, 's_hero', 2.30, 3.25, 'hero', 'laughM'),
    ('e_wake', 8.6, 'laugh_girl', 3.86, 4.56, 'girl', 'giggle'),
    ('e_shop', 15.0, 's_florist', 3.0, 3.75, 'florist', 'chuckle'),
    ('e_shop', 24.7, 'laugh_hero', 14.08, 15.0, 'hero', 'chuckle'),
    ('e_cafe', 11.3, 's_friend', F[2][0], F[2][1], 'friend', 'laughF'), ('e_cafe', 11.55, 'laugh_girl', 5.70, 7.72, 'girl', 'laughF'),
    ('e_cafe', 17.1, 'laugh_girl', 14.92, 16.0, 'girl', 'laughF'), ('e_cafe', 17.3, 's_friend', F[4][0], F[4][1], 'friend', 'giggle'),
    ('e_cafe', 28.6, 's_friend', F[4][0], F[4][1], 'friend', 'giggle'),
    ('e_r1', 21.5, 'laugh_girl', 3.86, 4.56, 'girl', 'giggle'), ('e_r1', 21.8, 'laugh_hero', 14.08, 15.0, 'hero', 'chuckle'),
    ('e_r2', 9.0, 'laugh_girl', 5.70, 7.72, 'girl', 'laughF'), ('e_r2', 9.25, 'laugh_hero', 1.86, 3.62, 'hero', 'laughM'),
    ('e_r2', 16.8, 'laugh_girl', 14.92, 16.0, 'girl', 'laughF'),
    ('e_r2', 32.8, 'laugh_girl', 3.86, 4.56, 'girl', 'giggle'),
    ('e_end', 2.0, 'laugh_hero', 14.08, 15.0, 'hero', 'chuckle'), ('e_end', 2.1, 'laugh_girl', 14.92, 16.0, 'girl', 'laughF'),
]
