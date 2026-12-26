# Vehicle Destruction (Godot 4, GDScript)

Five self-driving vehicles smash through ten walls of physics bricks. Built for 9:16 YouTube Shorts.
Detailed 3D vehicles with crumpling bodies and breaking glass, photo-scanned materials and a photo sky.
Model licenses and the required credit lines are in [CREDITS.md](CREDITS.md).

## Запуск на Mac (Apple Silicon)
1. Скачай Godot 4.3 или новее (обычную версию, не .NET): https://godotengine.org/download/macos
2. Распакуй и открой Godot → **Import** → выбери `godot/vehicle-destruction/project.godot`.
3. При первом открытии Godot импортирует модели и текстуры (около минуты).
4. Нажми **F5** (▶ справа вверху).

Проект проверен на Godot 4.3 (Linux). На Mac он ещё не запускался.

## Кнопки
| Кнопка | Что делает |
|---|---|
| PLAY | выбранная в списке машина |
| RANDOM CHALLENGE | случайная машина и случайное условие (turbo, reinforced walls и т.д.) |
| RUN ALL VEHICLES | все 5 машин по очереди и итоговая таблица |
| RECORD MODE | открывает второе окно, записывает случайное испытание в `recordings/*.avi` (1080×1920, 60 fps, со звуком) и закрывает его |
| RESET ARENA | восстанавливает стены |

`Esc` — назад в меню. YouTube принимает `.avi` без конвертации.

## Запись без кликов (полная автоматизация)
Если проект ещё ни разу не открывали в редакторе, сначала один раз импортируй ресурсы:
```bash
/Applications/Godot.app/Contents/MacOS/Godot --headless --path godot/vehicle-destruction --import
```
```bash
/Applications/Godot.app/Contents/MacOS/Godot --path godot/vehicle-destruction --write-movie "$PWD/short.avi" --fixed-fps 60 -- --autorun=random --seed=123
```
`--autorun=random|all|mini|taxi|super|monster|bus`. Один и тот же `--seed` задаёт ту же машину и те же условия.

`--autorun=short --seed=5` снимает готовый Short (крючок, выбор машины, пять заездов, таблица). Как из него собрано
видео с голосом и звуками: `videos/game-01-ten-walls/`.

## Как решается исход
Кирпичи — настоящие физические тела и разлетаются от удара. Победу или поражение решают **правила игры**:
у машины есть прочность (`scripts/vehicle_catalog.gd`), каждая стена отнимает здоровье по своей твёрдости
(`scripts/brick_wall.gd`) плюс случайный разброс ±20% и модификатор испытания.
Смятие кузова — заранее подготовленные формы деформации, которые усиливаются с уроном. Это не мягкотельная
физика как в BeamNG: вмятины не зависят от точного места удара.

Результаты всех заездов: `~/Library/Application Support/Godot/app_userdata/Vehicle Destruction/results.json`.

## Структура
```
scenes/main.tscn          точка входа
scripts/main.gd           меню → заезды → результат, аргументы командной строки
scripts/arena.gd          небо, солнце, асфальт, отбойники, лес, старт и финиш
scripts/vehicle.gd        VehicleBody3D: разгон, смятие, стёкла, обломки, потеря колеса
scripts/vehicle_catalog.gd  параметры 5 машин
scripts/fx.gd             пыль, дым, огонь, искры, осколки, трещины
assets/                   модели, текстуры, небо
scripts/brick_wall.gd     стены из отдельных кирпичей
scripts/challenge.gd      генератор испытаний
scripts/run.gd            отсчёт, удары, победа/поражение
scripts/camera_director.gd  камера, тряска, планы
scripts/hud.gd, main_menu.gd  интерфейс
scripts/sfx.gd            синтезированные звуки
scripts/recorder.gd, results_log.gd
tests/                    drive_test, balance_test (headless), ui_test (нужен экран)
```

## Тесты
```bash
godot --headless --path . --fixed-fps 120 -s tests/balance_test.gd
```
