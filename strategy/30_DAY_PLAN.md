# 30 дней: американские YouTube Shorts «Choose your car»

Аудитория: США, английский язык в роликах. 2 ролика в день, 60 роликов.
Это рабочий план проверки формата, а не обещание просмотров: гарантировать их не может никто.

## Что измерено, а что предположение

| Тип | Что |
|---|---|
| Факт по нашим данным | Прошлые мультяшные ролики набирали 0–5 просмотров. Ролики из новой игры ещё не публиковались, данных по ним нет. |
| Проверено в игре | Режимы, исходы заездов, длина ролика (26–40 секунд). |
| Предположение | Время публикации, целевые проценты удержания, какие режимы зайдут лучше. |

## Время публикации

- **12:30 ET** (21:30 по Дубаю) и **18:30 ET** (03:30 по Дубаю на следующий день).
- Источники (Buffer, SocialPilot, PostFast) расходятся. Через 2 недели сравните два слота по своим данным и при необходимости сдвиньте.
- Планируйте публикацию в самой YouTube Studio. Бесплатный тариф Metricool даёт 20 постов в месяц, а здесь их 60.

## Как устроен каждый ролик

| Время | Что на экране | Зачем |
|---|---|---|
| 0–1.7 с | Грузовик пробивает стекло, бочки и кирпич в замедлении, вопрос крупно | не дать пролистнуть |
| 1.7–4.4 с | Четыре машины в ячейках «CHOOSE ONE», пролёт над препятствиями | зритель выбирает номер и ждёт |
| 4.4 с – конец | Заезды по очереди, счётчик и полоска прочности | напряжение растёт, победитель последним |
| финал 2.5 с | «DID YOU GUESS RIGHT? COMMENT YOUR NUMBER» | комментарии |

Расписание времени меняется от ролика к ролику вместе с исходами.

## Производство на день

```bash
godot --headless --path godot/vehicle-destruction -- --autorun=make --plan=../../strategy/plan.json --day=1
```

Команда сама подбирает сценарий с интересным исходом, записывает два MP4 и два текстовых файла с названием и описанием в `godot/vehicle-destruction/recordings/`.

Перед публикацией посмотрите каждый ролик целиком: машину видно, текст не обрезан, звук есть.

## Календарь

Названия на экране и в `plan.json` уже заданы. Машины и вопрос меняются автоматически.

<!-- calendar -->
| День | Дата | 12:30 ET (21:30 Дубай) | 18:30 ET (03:30 Дубай, следующий день) |
|---|---|---|---|
| 1 | 01-04 | gauntlet · Which Car Survives EVERYTHING? | walls · Which Car Breaks All 10 Walls? |
| 2 | 01-05 | lava · Which Car Can Jump the Lava? | bridge · Which Car Can Cross This Bridge? |
| 3 | 01-06 | boom · Which Car Survives the Explosions? | gauntlet · Glass, Hammer, Lava: Pick Your Car |
| 4 | 01-07 | walls · Wood to Steel: Who Gets Furthest? | lava · Don't Pick the Wrong Car |
| 5 | 01-08 | bridge · Too Heavy to Cross? | boom · 4 Cars vs The Explosive Road |
| 6 | 01-09 | walls · Pick a Car Before the Steel Wall | lava · Who Clears the Big Jump? |
| 7 | 01-10 | bridge · 4 Cars vs The Weakest Bridge | boom · Only the Toughest Survives |
| 8 | 01-11 | gauntlet · Only One of These Finishes | walls · Only One Car Gets Through 10 Walls |
| 9 | 01-12 | lava · Too Slow = Lava | bridge · Max 2 Tons: Who Ignores It? |
| 10 | 01-13 | boom · Boom or Finish? | gauntlet · Would Your Car Make It? |
| 11 | 01-14 | lava · 4 Cars vs Giant Lava Jump | bridge · Will the Bridge Hold Your Car? |
| 12 | 01-15 | boom · Guess Who Gets Blown Up | gauntlet · 4 Cars, 1 Impossible Road |
| 13 | 01-16 | walls · Small Car vs Heavy Truck: 10 Walls | lava · Can the Bus Jump This? |
| 14 | 01-17 | bridge · Fast Enough to Beat Gravity? | boom · Small Car vs Explosions |
| 15 | 01-18 | gauntlet · Guess the Survivor | walls · Guess Where Your Car Stops |
| 16 | 01-19 | bridge · Guess Which One Falls | boom · Your Car vs 3 Blasts |
| 17 | 01-20 | gauntlet · Which One Would You Drive Here? | walls · Which One Survives the Last Wall? |
| 18 | 01-21 | lava · Guess Who Lands It | bridge · Heavy vs Fast: Bridge Test |
| 19 | 01-22 | boom · How Many Blasts Can It Take? | gauntlet · Can ANY Car Finish This? |
| 20 | 01-23 | walls · 10 Walls, 4 Cars, 1 Winner? | lava · The Lava Jump Test |
| 21 | 01-24 | boom · Pick Your Survivor | gauntlet · The Road That Wrecks Cars |
| 22 | 01-25 | walls · Can Your Car Beat Concrete? | lava · Speed vs Lava: Who Wins? |
| 23 | 01-26 | bridge · The Bridge Keeps Getting Weaker | boom · The Most Explosive Road |
| 24 | 01-27 | gauntlet · Choose Wisely: Only Some Survive | walls · Who Makes It to the Steel? |
| 25 | 01-28 | lava · Would Your Car Clear It? | bridge · Who Makes It Across? |
| 26 | 01-29 | gauntlet · Who Reaches the Finish Line? | walls · Your Car vs 10 Walls |
| 27 | 01-30 | lava · One Jump Too Far? | bridge · Pick a Car, Cross the Lava |
| 28 | 01-31 | boom · Who Drives Out Alive? | gauntlet · Your Car vs The Gauntlet |
| 29 | 02-01 | walls · The Wall That Stops Everyone? | lava · Pick the Best Jumper |
| 30 | 02-02 | bridge · Don't Break the Bridge | boom · Armor Test: Explosions |
<!-- /calendar -->

Даты условные: поставьте в `strategy/make_plan.py` день старта нового канала и выполните `python3 strategy/make_plan.py`.

## Что смотреть в YouTube Studio

Раз в неделю, по каждому ролику (не раньше чем через 72 часа после публикации):

| Метрика | Где | Ориентир (наше предположение, не норма YouTube) |
|---|---|---|
| Viewed vs. swiped away | Охват | 70% и выше «посмотрели» |
| Average percentage viewed | Вовлечённость | 80% и выше |
| Average view duration | Вовлечённость | 25 с и выше |
| Подписчики на 1000 просмотров | Расширенная аналитика | растёт от недели к неделе |
| География | Аудитория | доля США |

## Правила решений

- **Конец 1-й недели (14 роликов):** сравнить медиану «viewed vs swiped» по режимам. Выборка маленькая, поэтому ничего не удалять из формата, только дать лучшему режиму на один слот в неделю больше.
- **Конец 2-й недели:** если «посмотрели» меньше 50%, менять первые 2 секунды (другой крупный план, другой вопрос), а не увеличивать число роликов.
- **Если досматривают плохо в середине:** открыть график удержания и найти секунду провала. Обычно это самый долгий заезд: убрать в этом режиме одно препятствие.
- Менять по одной вещи за раз, иначе непонятно, что сработало.

## Главный риск: однообразие и монетизация

YouTube не платит за «inauthentic content»: массовые однотипные ролики по шаблону. Пять режимов и пять машин быстро начнут повторяться. Поэтому каждую неделю нужно добавлять новое. Этого в игре **пока нет**, это план разработки:

| Неделя | Что добавить |
|---|---|
| 2 | новые препятствия (вода, шипы, пресс) и новые реплики диктора |
| 3 | мотоцикл и грузовик с прицепом |
| 4 | новый формат: две машины одновременно на соседних полосах |

Одни и те же фразы диктора в 60 роликах тоже выглядят как шаблон. Набор из 30–40 новых фраз в ElevenLabs стоит примерно 300 кредитов из 30 000 в месяц.

## Пороги монетизации

| | Сейчас | С 1 февраля 2027 для новых заявок (по сторонним источникам) |
|---|---|---|
| Подписчики | 1 000 | 1 000 |
| Shorts за 90 дней | 10 млн просмотров | 20 млн просмотров |
| или часы за 365 дней | 4 000 | 8 000 |

Официальную страницу YouTube из этой среды открыть не удалось. Проверьте цифры в YouTube Studio → «Заработок». Новый канал вряд ли успеет до 1 февраля, поэтому считайте по новым порогам.

Источники: [AIR Media-Tech](https://air.io/en/trending/youtube-updates-its-monetization-rules-what-creators-need-to-know), [ChorusWire](https://choruswire.com/tech/youtube-partner-program-2027-8000-watch-hours-20-million-shorts-views/), [Fliki](https://fliki.ai/blog/new-youtube-monetization-requirements).

## Права

- Модели машин и деревьев: CC BY 4.0, авторы перечислены в файле описания каждого ролика. Не удаляйте этот список.
- Диктор: голос ElevenLabs на платном тарифе с коммерческой лицензией.
- Звуки по умолчанию генерирует сама игра. Звуки Epidemic Sound лицензируются на один ролик, в следующий их переносить нельзя.
- «Made for kids»: «No», ролики для общей аудитории. Если начнёте обращаться к детям, отметка должна быть «Yes».
