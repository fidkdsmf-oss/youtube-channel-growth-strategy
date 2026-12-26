# Wreck Trials (Godot 4, GDScript)

Игра для вертикальных роликов «Choose your car»: четыре машины по очереди проходят стены, стекло, взрывные бочки,
молот, рушащийся мост и прыжки через лаву. Игра сама монтирует ролик: авария в первые две секунды, выбор номера,
заезды с разных камер, голос и звуки, финал с вопросом в комментарии.

Лицензии моделей и обязательные строки авторства: [CREDITS.md](CREDITS.md).

## Запуск на Mac (Apple Silicon)
1. Скачайте Godot 4.3 или новее (обычную версию, не .NET): https://godotengine.org/download/macos
2. Godot → **Import** → `godot/vehicle-destruction/project.godot`. Первый импорт занимает около минуты.
3. **F5**.
4. Для готового MP4 нужен ffmpeg: `brew install ffmpeg`. Без него получится `.avi`, YouTube его тоже принимает.

Проект проверен на Godot 4.3 в Linux. **На Mac он ещё не запускался.**

## Меню
| Элемент | Что делает |
|---|---|
| CHALLENGE | Ten walls, Gauntlet, Lava jumps, Bridge, Explosions |
| CARS | отметьте от 2 до 4 машин; если не отмечено, берутся 4 случайные |
| SEED | номер сценария: тот же номер даёт тот же ролик |
| WATCH THE VIDEO | показывает ролик в окне, без записи |
| RECORD VIDEO | подбирает интересный сценарий начиная с этого SEED, записывает MP4 и текст для YouTube |
| SURPRISE ME | случайное испытание и номер |
| DRIVE, RUN ALL, RESET | прежние режимы с десятью стенами |

`Esc` возвращает в меню. Файлы появляются в `recordings/`.

## Без меню (одна команда)
Один раз после скачивания проекта:
```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path godot/vehicle-destruction --import
```
Один ролик:
```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path godot/vehicle-destruction -- --autorun=make --mode=lava
```
Семь роликов разных типов:
```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path godot/vehicle-destruction -- --autorun=make --mode=mix --count=7
```
Ролики одного дня из 30-дневного плана:
```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path godot/vehicle-destruction -- --autorun=make --plan=../../strategy/plan.json --day=1
```
Дополнительно: `--cars=mini,taxi,super,bus`, `--seed=123`, `--dry=1` (только показать выбранный сценарий).

Во время записи откроется окно игры: это нормально, не закрывайте его.

## Свой сценарий без правки кода
Скопируйте `scenarios/example.json`, поменяйте вопрос, машины и список препятствий и запустите:
```bash
/Applications/Godot.app/Contents/MacOS/Godot --path godot/vehicle-destruction -- --autorun=course --scenario=res://scenarios/example.json
```
Типы: `glass`, `barrels`, `hammer`, `wall` (`tier` 0–4), `lava` (`width` в метрах), `bridge` (`length`, `capacity` в кг).
Свой сценарий не проверяется на интересный исход.

## Звук
Голос лежит в `audio/voice/`. Звуки игра создаёт сама. Если положить свои лицензированные файлы в
`audio/sfx_local/` (`explosion.mp3`, `glass.mp3`, `crash.mp3`, `bricks.mp3`, `clang.mp3`, `snap.mp3`, `splash.mp3`,
`cheer.mp3`, `whoosh.mp3`, `boom.mp3`), она возьмёт их. Эта папка не попадает в git: звуки Epidemic Sound
лицензируются на один ролик.

## Как решается исход
Кирпичи, доски, бочки и осколки — физические тела. Победу или поражение решают **правила игры**: у машины есть
прочность и вес, каждое препятствие отнимает здоровье, мост рушится под машиной тяжелее лимита, прыжок зависит
от скорости. Смятие кузова — заранее подготовленные формы, а не мягкотельная физика как в BeamNG.

## Структура
```
scripts/main.gd                 меню, запуск режимов, аргументы
scripts/course/course.gd        сценарии: режимы и расстановка препятствий
scripts/course/ob_*.gd          препятствия
scripts/course/course_run.gd    один заезд: урон, победа или поражение
scripts/course/course_director.gd  монтаж ролика
scripts/course/maker.gd         подбор сценария, запись, MP4
scripts/course/publish.gd       название, описание, теги
scripts/voice.gd, sfx.gd        голос и звуки
scripts/camera_director.gd      камеры
```

## Тесты
```bash
godot --headless --path . --fixed-fps 30 -s tests/course_test.gd
```
```bash
godot --headless --path . --fixed-fps 120 -s tests/balance_test.gd
```
`tests/ui_test.gd` проверяет меню, ему нужен экран.
