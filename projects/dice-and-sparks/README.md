# Dice & Sparks · опыт разработки до 1.3.1

DS в записях обозначает этот проект. Срез игры — `670b440`. Номер роли указывает получателя опыта. Участие этих персонажей в прошлом не предполагается. Даты в JSON относятся к разбору. Номер проверяющего обозначает роль в ретроспективе.

## Перед следующим плейтестом

- В одном сценарии после батута деньги накапливались без новой цели. В другом на 210-й модельной секунде появилась подсказка открыть вкладку, на 211-й — купить поставку. [Подсказка о недостающем условии](reviews/design-guide-proposal.json) остаётся гипотезой.
- Измерять финиш казино, развитие дерева и достижения в одном прогоне. Числа старых симуляций относятся к своим версиям и стратегиям. До проверки обучения на людях отчёт 1.3.1 рекомендовал сохранить цены и награды.
- 45 штатных сценариев и 51 проверка карточек относятся к разным наборам. При повторении сбоя перетаскивания фиксировать состояние до закрытия карточки и координаты отпускания.
- Удалённые механики и оформление остаются в архиве. Виртуальные игроки проверяют маршруты. Эмоции и намерение купить требуют живых участников.

## Распределение

52 персональных метода для 40 ролей и [6 общих методов](../../knowledge/shared/README.md). Смежные методы, например проверка границы музыкального цикла, не означают авторство материалов.

| Получатель | Персональные методы |
| --- | --- |
| [02 · Кодекс](../../studio/profiles/02.md) | [Передача проекта с живой точкой возврата](../../knowledge/people/02/ds-r-handoff.json) |
| [03 · Александр](../../studio/profiles/03.md) | [Сохранить удачное действие при смене прогрессии](../../knowledge/people/03/ds-r-direction.json) |
| [04 · Виктория](../../studio/profiles/04.md) | [Связать решение с версией и заменившей его правкой](../../knowledge/people/04/ds-r-planning.json) |
| [05 · Даниил](../../studio/profiles/05.md) | [Выделить вопрос для живого теста из модельного результата](../../knowledge/people/05/ds-r-product.json) |
| [06 · Максим](../../studio/profiles/06.md) | [Определить финиш до оценки длительности](../../knowledge/people/06/design-goals.json) · [Отделять эффект действия от фонового прогресса](../../knowledge/people/06/design-reward.json) |
| [07 · Артём](../../studio/profiles/07.md) | [Отключать влияние удалённого правила без потери истории](../../knowledge/people/07/design-retirement.json) · [Зафиксировать момент выбора эффекта](../../knowledge/people/07/design-snapshot.json) |
| [08 · Илья](../../studio/profiles/08.md) | [Проверить точную границу и пропуск этапов](../../knowledge/people/08/design-boundaries.json) · [Измерять долю последнего этапа в каждом прохождении](../../knowledge/people/08/design-tail.json) |
| [09 · Дарья](../../studio/profiles/09.md) | [Не подменять текущую задачу досрочно выполненной](../../knowledge/people/09/design-focus.json) · [Проверять путь к предпосылке скрытого действия](../../knowledge/people/09/design-prerequisite.json) |
| [11 · Андрей](../../studio/profiles/11.md) | [Разделить публичное название и идентичность данных](../../knowledge/people/11/ds-boundaries.json) · [Проверять блокировку в независимом процессе](../../knowledge/people/11/ds-exclusion.json) |
| [12 · Никита](../../studio/profiles/12.md) | [Отделить попытку ввода от выполненного действия](../../knowledge/people/12/ds-held-input.json) · [Зафиксировать входные данные действия до анимации](../../knowledge/people/12/ds-snapshot.json) |
| [13 · Сергей](../../studio/profiles/13.md) | [Проверять смысл полей после импорта](../../knowledge/people/13/ds-migration.json) · [Не затирать читаемый резерв во время восстановления](../../knowledge/people/13/ds-recovery.json) |
| [14 · Кирилл](../../studio/profiles/14.md) | [Отделить анимацию элемента от области взаимодействия](../../knowledge/people/14/ds-hitboxes.json) · [Согласовать показ цены и списание](../../knowledge/people/14/ds-price.json) |
| [17 · Павел](../../studio/profiles/17.md) | [Создавать стенд с отключёнными чтением и записью](../../knowledge/people/17/ds-sandbox.json) |
| [18 · Екатерина](../../studio/profiles/18.md) | [Закрепить форму элемента за типом действия](../../knowledge/people/18/ds-r-art.json) |
| [19 · Анна](../../studio/profiles/19.md) | [Проверить список при появлении закреплённого управления](../../knowledge/people/19/ds-r-layout.json) |
| [20 · Мария](../../studio/profiles/20.md) | [Ограничивать зерно границами рисунка](../../knowledge/people/20/ds-r-2d.json) |
| [22 · Полина](../../studio/profiles/22.md) | [Проверять перенос содержимого при деформации поверхности](../../knowledge/people/22/ds-r-motion.json) |
| [23 · Егор](../../studio/profiles/23.md) | [Один источник времени для эффекта и звука](../../knowledge/people/23/ds-r-fx.json) |
| [24 · Михаил](../../studio/profiles/24.md) | [Проверять микс после выключения и восстановления](../../knowledge/people/24/ds-r-mix.json) |
| [25 · София](../../studio/profiles/25.md) | [Проверка границы зацикленного сопровождения](../../knowledge/people/25/ds-r-loop.json) |
| [26 · Дмитрий](../../studio/profiles/26.md) | [Различать ранний выбор и накопленный результат](../../knowledge/people/26/design-cycle.json) · [Сравнивать последствия покупки на нескольких рубежах](../../knowledge/people/26/design-milestones.json) |
| [27 · Леонид](../../studio/profiles/27.md) | [Сверять последовательности на одинаковых начальных состояниях](../../knowledge/people/27/design-rng.json) · [Рассчитать порог окупаемости ручной команды](../../knowledge/people/27/design-threshold.json) |
| [28 · Валерия](../../studio/profiles/28.md) | [Разложить результат составной стратегии](../../knowledge/people/28/design-attribution.json) · [Дополнять медианы числом выигранных пар](../../knowledge/people/28/design-confidence.json) |
| [29 · Ольга](../../studio/profiles/29.md) | [Сверять сценарии с итоговыми запусками](../../knowledge/people/29/ds-coverage.json) |
| [30 · Вадим](../../studio/profiles/30.md) | [Сохранять первый сбой до повторов](../../knowledge/people/30/ds-intermittent.json) |
| [31 · Григорий](../../studio/profiles/31.md) | [Защитить сценарий от внешних действий](../../knowledge/people/31/ds-input.json) · [Ожидать доступности действия с явным пределом](../../knowledge/people/31/ds-wait.json) |
| [32 · Владимир](../../studio/profiles/32.md) | [Проверять паспорт каждого варианта поставки](../../knowledge/people/32/ds-exports.json) |
| [33 · Елена](../../studio/profiles/33.md) | [Различать техническую полноту и качество перевода](../../knowledge/people/33/ds-locales.json) |
| [34 · Кристина](../../studio/profiles/34.md) | [Сверять комплект для каждой витрины по назначению файлов](../../knowledge/people/34/ds-r-marketing.json) |
| [35 · Анастасия](../../studio/profiles/35.md) | [Отделить жалобу от способа её воспроизведения](../../knowledge/people/35/ds-r-feedback.json) |
| [36 · Олег](../../studio/profiles/36.md) | [Разделять техническую сборку и готовность витрины](../../knowledge/people/36/ds-r-publish.json) |
| [37 · Лиза](../../studio/profiles/37.md) | [Где заканчивается цепочка подсказок](../../knowledge/people/37/2027-01-01-tutorial-gap.json) |
| [38 · Глеб](../../studio/profiles/38.md) | [Цена тактического преимущества в повторных командах](../../knowledge/people/38/2027-01-01-input-cost.json) |
| [39 · Юлия](../../studio/profiles/39.md) | [Разделить автоматизацию и частоту возвращения](../../knowledge/people/39/2027-01-01-return-cadence.json) |
| [40 · Варвара](../../studio/profiles/40.md) | [Проверять отложенную выгоду на нескольких рубежах](../../knowledge/people/40/2027-01-01-delayed-benefit.json) |
| [41 · Матвей](../../studio/profiles/41.md) | [Сравнивать первую награду и одинаковый накопленный результат](../../knowledge/people/41/2027-01-01-reset-timing.json) |
| [42 · Руслан](../../studio/profiles/42.md) | [Разделить эффект частоты действий и набора усилений](../../knowledge/people/42/2027-01-01-action-frequency.json) |
| [43 · Виктор](../../studio/profiles/43.md) | [Разделить финиш, личный рекорд и полноту коллекции](../../knowledge/people/43/2027-01-01-late-game.json) |
| [44 · Ярослав](../../studio/profiles/44.md) | [Различать частоту активации и вклад в достижение цели](../../knowledge/people/44/2027-01-01-trigger-impact.json) |
| [45 · Ксения](../../studio/profiles/45.md) | [Проверить промежуток между исчерпанием целей и концом демо](../../knowledge/people/45/2027-01-01-demo-end.json) |

Без персональных записей — 01 Владелец, 10 Алиса, 15 Роман, 16 Антон, 21 Денис, 46 Фёдор, 47 Вероника, 48 Борис. Владелец является человеком. Для остальных семи профилей недостаточно отдельных свидетельств по их специализации. Общие методы доступны всем.

## Наблюдения по игре

37 проверенных наблюдений и одна гипотеза. Статус относится к наблюдению, рекомендации требуют отдельной проверки.

| Роль | Наблюдение | Статус |
| --- | --- |
| Александр | [Быстрый финал прототипа и ценность удара](reviews/ds-p-first.json) | Проверено |
| Максим | [Как менялась цель прохождения](reviews/design-campaign.json) | Проверено |
| Артём | [Состояния при вознесении и смене печати](reviews/design-cycles.json) | Проверено |
| Артём | [Что исключили из действующих стратегий](reviews/design-retired.json) | Проверено |
| Илья | [Три разных критерия окончания](reviews/design-finish.json) | Проверено |
| Дарья | [До открытия поставки показать требуемый материал и цену](reviews/design-guide-proposal.json) | Гипотеза |
| Дарья | [Задание после батута зависит от открытия материала](reviews/design-guide.json) | Проверено |
| Андрей | [Различать конфликт процессов и недоступность блокировки](reviews/engineering-guard.json) | Проверено |
| Андрей | [Границы совместимости от прототипа до 1.3.1](reviews/engineering-save-lineage.json) | Проверено |
| Никита | [Состояние на старте броска и новый ввод после завершения](reviews/engineering-input.json) | Проверено |
| Сергей | [Разделить текущие правила и архивные события](reviews/engineering-legacy-state.json) | Проверено |
| Сергей | [Сохранить единственную читаемую копию при сбое](reviews/engineering-recovery.json) | Проверено |
| Кирилл | [Отдельно проверять координаты и цену покупки](reviews/engineering-shop.json) | Проверено |
| Екатерина | [Последовательность изменений билетов и навигации](reviews/ds-p-tickets.json) | Проверено |
| Анна | [Сокращение карточки первого знакомства](reviews/ds-p-cards.json) | Проверено |
| Мария | [Отделить результат грани от значения для подсчёта](reviews/ds-p-book.json) | Проверено |
| Полина | [Сохранить группу костей в кадре до расчёта](reviews/ds-p-victory.json) | Проверено |
| Егор | [Перенос счётчика меняет траекторию частиц](reviews/ds-p-header.json) | Проверено |
| Михаил | [Отделить общий уровень от отдельных каналов и сигналов](reviews/ds-p-sound.json) | Проверено |
| Дмитрий | [Несопоставимые модели полного прохождения](reviews/design-pace-history.json) | Проверено |
| Дмитрий | [Быстрая первая награда и поздняя полная сборка](reviews/design-supply.json) | Проверено |
| Леонид | [Цена удержаний в командах](reviews/design-holds.json) | Проверено |
| Валерия | [Ранний сброс и шесть вложенных очков](reviews/design-resets.json) | Проверено |
| Ольга | [Проверка 1.3.1 и незакрытые наблюдения](reviews/engineering-qa.json) | Проверено |
| Владимир | [Две поставки с независимыми профилями](reviews/engineering-release.json) | Проверено |
| Елена | [Матрица карточек материалов RU, EN, ES](reviews/engineering-localization.json) | Проверено |
| Кристина | [Ребрендинг и два локализованных комплекта](reviews/ds-p-market.json) | Проверено |
| Анастасия | [Не менять цены по одному симптому обучения](reviews/ds-p-feedback.json) | Проверено |
| Олег | [Отделить Windows-поставку от оценки веб-порта](reviews/ds-p-platform.json) | Проверено |
| Лиза | [После батута новичку может не хватить следующей цели](reviews/player-01-tutorial-gap.json) | Проверено |
| Глеб | [Удержание трёх граней ускорило первое очко ценой повторов](reviews/player-02-input-cost.json) | Проверено |
| Юлия | [Редкие посещения магазина сократили ввод и доход за модельное окно](reviews/player-03-return-cadence.json) | Проверено |
| Варвара | [Поставки окупаются на разных стадиях коллекции](reviews/player-04-delayed-benefit.json) | Проверено |
| Матвей | [Частые вознесения раньше дают талант, но позже достигают шести очков](reviews/player-05-reset-timing.json) | Проверено |
| Руслан | [Серия с усилителями заметнее влияет на деньги, чем на искры](reviews/player-06-action-frequency.json) | Проверено |
| Виктор | [Последнее казино и полный набор кубиков требуют разных проверок](reviews/player-07-late-game.json) | Проверено |
| Ярослав | [Частота срабатываний печати плохо объясняет скорость получения очка](reviews/player-08-trigger-impact.json) | Проверено |
| Ксения | [Достижения демо могут закончиться раньше лимита искр](reviews/player-09-demo-end.json) | Проверено |

## Источники и границы

Пути QA/, HANDOFF.md и комплекты продвижения обозначают локальные материалы. Личные чаты, профили игроков, изображения, EXE, аудио и необработанные логи не скопированы. Учитывались исходники, отчёты, девять виртуальных сценариев и записанные наблюдения живой пробы. Игра заново не запускалась.

Для полной выборки из корня студии используй `python -X utf8 tools/memory.py search --project dice-and-sparks --all`. При работе с другими играми этот идентификатор не указывай.

## История версий

В 0.4.x и 0.5.x часть промежуточных решений сохранилась только в исторических отчётах. Их нельзя датировать по одному итоговому коммиту.

| Ревизия | Изменение |
| --- | --- |
| `6c9b342` | Preserve the playable Loaded Dice demo v0.1.0 |
| `2018e35` | Loaded Dice 0.2.5: add six-table campaign, dice workshop, talents, audio and UI tests |
| `39a8013` | Loaded Dice 0.3.22: add dice evolution, inventory, quick upgrades and shop UI |
| `65e5f93` | Dice & Sparks 1.0.0: add casino campaign, ascension, active play and lifetime statistics |
| `6de42c5` | Add standalone Dice & Sparks demo with separate saves and a 1,800-spark goal |
| `d637b14` | Document Windows builds, testing and pre-release checks |
| `57d9dac` | Isolate scripted demo UI test from live input and check dice before settlement |
| `03e4717` | Dice & Sparks 1.1.0 |
| `37d4767` | Add Codex play action for the latest full Windows build or playtest |
| `2214a23` | Wait for victory and table transitions before UI test interactions |
| `3289886` | Turn the shop and strike upgrades into tear-off tickets with chalk selection and fixed controls |
| `4daba25` | Space out nine tickets and put pause and resume actions on the trampoline stub |
| `4a5b9f8` | Dice & Sparks 1.2.0 |
| `0fb1d5c` | Scroll seven roomy shop tickets between pinned quantity controls and auto-roll footer |
| `4321b44` | Dice & Sparks 1.2.1 |
| `7177d69` | Draw a clean tilted chalk oval with grain confined to the stroke |
| `afb20ad` | Hide the auto-roll footer until the trampoline is purchased |
| `9edafe4` | Dice & Sparks 1.2.2 |
| `c7978bc` | Use compact currency for shop quotes, torn stubs and merge and hold hints |
| `12466dc` | Group tickets below the unchanged header and use the eighth slot until auto-roll unlocks |
| `27c6480` | Dice & Sparks 1.2.3 |
| `d4ae9f3` | Show clickable scroll cues at the shop edges with more tickets |
| `2cb3203` | Dice & Sparks 1.2.4 |
| `559f27b` | Use frameless dark felt beneath all sidebar tabs |
| `226ff1e` | Dice & Sparks 1.2.5 |
| `e4862d8` | Lay out dice on felt and retire pair and stack actions in the drawer |
| `e54b8fb` | Dice & Sparks 1.2.6 |
| `5659bc8` | Add local-only talent sandbox without reading or writing player saves |
| `756661a` | Dim unaffordable dice packs on the felt |
| `2023824` | Dice & Sparks 1.2.7 |
| `356eddf` | Use beige paper for affordable dice packs |
| `c22e9dc` | Distinguish outlined dice controls from notched purchase tickets |
| `555af64` | Dice & Sparks 1.2.8 |
| `4d9d7af` | Compact the dice drawer and remove the per-tier supply discount |
| `4084870` | Match mystery die geometry and frame the selection in gold |
| `4d8f829` | Dice & Sparks 1.2.9 |
| `f9cdee1` | Retire the face editor and restore natural rolls for legacy profiles |
| `01c50ea` | Dice & Sparks 1.2.10 |
| `dae22a5` | Keep ledger tabs above the felt during casino transitions |
| `99097b9` | Simplify the shop quantity selector to one, ten and MAX |
| `56d9626` | Dice & Sparks 1.2.11 |
| `cac30cc` | Add fixed fine felt grain behind the game header |
| `b21ee24` | Align casino and spark meters and hide combo and task controls |
| `b36ae0c` | Show remaining casino bank in ten partially fillable segments |
| `3f0d80e` | Dice & Sparks 1.2.12 |
| `e3b0a2e` | Target the relocated spark meter and highlight available ascensions on both controls |
| `d4a94d0` | Soften the gold halo around ascension buttons |
| `4c590be` | Dice & Sparks 1.2.13 |
| `9180cc9` | Persist the active lesson and first-use material cards across runs |
| `86ef1f7` | Guide players through one action at a time with contextual highlights and die examples |
| `cc73d9d` | Dice & Sparks 1.3.0 |
| `20f1dd4` | Keep only the die, its primary trait and acknowledgment on discovery cards |
| `670b440` | Dice & Sparks 1.3.1 |
