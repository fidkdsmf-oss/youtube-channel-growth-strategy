# Pick or Perish #1: «Pick a Room. Nana Destroys 6.»

Тестовый шортс для нового интерактивного канала (см. `strategy/BRAINROT-CHANNEL-PLAN.md`).

## Комнаты (финальная нумерация)

| № | Комната | Судьба |
|---|---|---|
| 1 | Чердак | разрушена (6.4 с) |
| 2 | Спальня | **выжила**, твист: глаза под кроватью |
| 3 | Ванная | разрушена (14.3 с), уточка выжила |
| 4 | Кладовка | **выжила** |
| 5 | Кухня | разрушена (8.7 с) |
| 6 | Гостиная | разрушена (19.9 с), перед ударом Nana делает обманное движение к комнате 4 |
| 7 | Гараж | разрушена (16.6 с) |
| 8 | Подвал | разрушена (12.0 с), стиральная машина пытается убежать |

## Как собрано

- **Сцена и анимация:** `tools/nana_scene.py` + `tools/nana_anim.py`, Blender 4.0, рендер Eevee на CPU, 1080×1920, 30 fps, 900 кадров.
- **Графика поверх:** `compose.py`. Таймер, крестики, «SAFE», субтитры и призыв «COMMENT YOUR ROOM».
- **Озвучка:** Kokoro TTS (Apache-2.0), голос af_heart. Реплики в `lines.json`.
- **Звук и музыка:** `build_audio.py`. Всё синтезировано в коде, без сторонних сэмплов.
- **Громкость:** −14 LUFS, пик −2 dBTP.

## Метаданные для публикации

**Title:** `Pick a Room. Nana Destroys 6. 🏚️ #shorts`

**Description:**
```
Pick a room before the timer ends. Hard mode: Nana destroys 6 of 8 rooms.
Which room did you pick? Comment your number. Next episode, Nana goes for the room with the most comments.

Nana Grit is an original character. Animation, music and sound were made for this channel. The voice is synthetic.

#shorts #pickaroom #survivalchallenge #chooseone
```

- **Tags:** pick a room, choose a room, survival challenge, would you survive, hard mode, interactive game, nana
- **Категория:** Gaming
- **Made for kids:** No (хоррор-комедия для 13+)
- **Altered/synthetic content:** No. Анимация мультяшная, нереалистичная. Синтетический голос указан в описании.

## Источники и права

Сторонних материалов нет. Персонаж, модели, анимация, музыка и звуки созданы в этом проекте. Голос сгенерирован Kokoro (лицензия Apache-2.0, коммерческое использование разрешено). Шрифт DejaVu Sans Bold (свободная лицензия).
