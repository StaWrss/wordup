# WordUp Batch26.31 — UI Fix + Full App Upgrade

**Основа:** только пользовательский архив `WordUp_Batch26_30_Dictionary_Progress_Upgrade.zip`.
**Результат:** `WordUp_Batch26_31_Full_Upgrade.zip`
**Дата:** 2027-01-01

## Краткий итог

Выполнено адресное исправление раскладки кнопок оценки карточки и добавлены регрессионные проверки. Сохранены существующая архитектура приложения, словарь, алгоритм интервального повторения, ключи локального хранилища и формат резервной копии.

## Найденная причина проблемы карточек

В стилях присутствовали конкурирующие правила раскладки:
- общий мобильный `.actions` переключался на CSS Grid;
- отдельное позднее правило `#cardRatings` возвращало кнопкам `display:flex`;
- ширина кнопок и правила flex/grid задавались в разных местах каскада.

Это создавало неоднозначную раскладку именно у двух кнопок оценки. Исправление Batch26.31 задаёт `#cardRatings.actions` явную сетку из двух равных колонок на всех ширинах. Кнопки имеют `min-width:0`, одинаковую минимальную высоту, центрирование текста и перенос длинных надписей.

Дополнительно:
- карточка и текстовые блоки получили безопасный перенос длинных английских слов и переводов;
- блок инструментов карточки и Active Recall получил явную адаптивную сетку;
- поле ввода Active Recall ограничено шириной родительского блока;
- на узких экранах предусмотрено вертикальное расположение поля и кнопки показа ответа.

## Изменённые файлы

1. `app/index.html` — добавлены согласованные правила раскладки карточки и элементов управления. Существующий JavaScript обучения не переписывался.
2. `app/sw.js` — обновлено имя кэша до `wordup-pwa-batch26-31-20270101`, чтобы браузеры получили новую сборку.
3. `tests/test_batch26_31_regressions.py` — добавлены 5 регрессионных тестов.
4. `REPORT_v31.md` — этот отчёт.
5. `CHANGELOG.md` — дополнен изменениями Batch26.31.
6. `PUBLICATION_README.txt` — обновлена инструкция публикации.

Импортёр словаря, его тесты, `dictionary-extra.js`, иконки и манифест не изменялись.

## Аудит словарной базы

Проверены JSON-структура, обязательные поля, уровни CEFR и точные дубликаты по нормализованной паре `word + pos`.

| Уровень | Основная база | Дополнительная база | Всего |
|---|---:|---:|---:|
| A1 | 375 | 243 | 618 |
| A2 | 371 | 244 | 615 |
| B1 | 411 | 401 | 812 |
| B2 | 371 | 136 | 507 |
| C1 | 347 | 36 | 383 |
| C2 | 355 | 30 | 385 |
| **Всего** | **2 230** | **1 090** | **3 320** |

- Отсутствующие обязательные поля в активных карточках: 0.
- Точные дубликаты по `word + pos`: 0.
- Совпадения нормализованного написания headword независимо от POS: 0.
- У основной базы 1 495 карточек без поля `source`; дополнительная база имеет заполненный `source`.

**Новые активные слова в Batch26.31: 0.** В этом архиве нет нового проверенного лицензированного источника с переводами и примерами. Не стал добавлять сгенерированные слова и выдавать их за проверенную словарную редактуру. Семантическая правильность всех 3 320 переводов и CEFR-меток автоматически не доказывается структурными тестами.

## Аудит функциональности и сохранности

Проверены исходный код и наличие основных точек приложения: карточки, словарь, поиск/фильтры, статистика, Active Recall, отмена оценки, сохранение через localStorage и Service Worker.

Ключевые ограничения изменения:
- обработчики обучения и алгоритм повторения не менялись;
- ключи и формат локального хранения не менялись;
- формат резервной копии не менялся;
- словарные массивы не переписывались;
- обновление кэша выполняется под новым именем.

Это снижает риск миграции данных: Batch26.31 не выполняет миграцию и не удаляет пользовательские записи.

## Результаты тестирования

| Проверка | Результат |
|---|---|
| Существующие unit-тесты импортёра | 10/10 passed |
| Новые регрессионные тесты | 5/5 passed |
| Всего Python unit-тестов | **15/15 passed** |
| Синтаксис 3 inline JavaScript-блоков | passed (`node --check`) |
| Синтаксис Service Worker | passed (`node --check`) |
| JSON-структура CORE_WORDS и дополнительного словаря | passed |
| Обязательные поля активных карточек | passed |
| Дубликаты по нормализованной паре word + POS | 0 |
| Повторяющиеся ID HTML-элементов | 0 |
| Реальный интерактивный прогон Safari/iPhone | не выполнен |
| Реальный браузерный визуальный прогон | не выполнен |

Попытка запустить headless Chromium в среде сборки не дала рабочего результата, поэтому геометрия элементов на реальном устройстве не объявляется проверенной. Мобильное исправление проверено структурными CSS-регрессионными тестами, но его необходимо подтвердить на iPhone.

## Что осталось проверить вручную на iPhone

1. Открыть карточку с Active Recall выключенным и включённым.
2. Проверить кнопки «Не знаю» и «Знаю» в портретной ориентации.
3. Проверить длинное слово, длинный перевод и длинный пример.
4. Открыть и закрыть дополнительные элементы карточки.
5. Оценить карточку, отменить последнюю оценку и перезапустить приложение.
6. Проверить повторения, дневную цель, статистику и фильтры словаря.
7. Убедиться, что PWA загрузила новую версию после обновления Service Worker.

## Известные ограничения

- Safari/iPhone не был доступен для полноценного интерактивного QA в среде сборки.
- Полный визуальный регрессионный прогон всех экранов не выполнен.
- Не проводился браузерный round-trip экспорта/импорта резервной копии.
- Семантическая ручная вычитка всех переводов и примеров не проводилась.
- Новые карточки не добавлены, поскольку не было источника, позволяющего надёжно подтвердить перевод, POS, CEFR и право на включение данных.

## Вывод

Batch26.31 содержит конкретное исправление конфликтующей раскладки кнопок карточки, адаптивные правила для длинного текста и Active Recall, обновлённый PWA cache name и регрессионные тесты. Словарь и механика обучения оставлены без рискованных изменений. Сборка готова для публикации и последующей проверки на iPhone; считать мобильный визуальный QA завершённым до такой проверки нельзя.


## Дополнительная правка интерфейса по скриншотам — Batch26.31.1

После проверки скриншотов выявлено, что проблема была не только в ширине кнопок: отдельная строка отмены оценки оставалась в потоке страницы, хотя сама кнопка была скрыта. Поэтому отображалась пустая рамка/пустая область. Также интерфейс карточки содержал несколько второстепенных элементов, которые перегружали мобильный экран.

Внесены дополнительные изменения:
- Удалена кнопка «Экспорт CSV» из панели словаря.
- Убрана кнопка аудиовоспроизведения с карточки.
- Поле ручного ввода перевода удалено из основного потока карточки.
- Строка отмены оценки теперь полностью скрыта до появления доступного действия и не резервирует пустое место.
- Переключатель Active Recall оставлен компактным, чтобы режим можно было включать и выключать.
- При выключенном Active Recall на карточке доступны только две оценки: «Не знаю» и «Знаю» (после открытия ответа).
- При включённом Active Recall доступны «Показать перевод» и «Не знаю». После показа перевода первая кнопка превращается в «Знаю».
- В режиме Active Recall «Не знаю» можно нажать до показа перевода.
- Сохранены алгоритм SRS, обработчики оценок, отмена последней оценки и резервное копирование прогресса.

### Повторная проверка
- Python unit tests: 18/18 пройдены.
- JavaScript syntax check: 3/3 script-блока пройдены через `node --check`.
- Проверка словарной базы и прежние регрессионные проверки включены в общий прогон.
- Реальный запуск на iPhone/Safari и проверка жестов/высоты экрана в этой среде недоступны; необходима проверка после публикации.

Примечание: удалена именно кнопка CSV-экспорта словаря. Экспорт пользовательского прогресса и резервной копии в разделе «Прогресс» сохранён.


## Batch26.31.2 — Active Recall input workflow

At the user's request, Active Recall now uses an actual answer-entry workflow:
- The mode switch remains visible.
- While Active Recall is enabled, the card controls show a translation input, a "Проверить" button, and "Не знаю".
- Submitting a non-empty answer with "Проверить" reveals the card's translation and examples; the user then rates the result with "Не знаю" or "Знаю".
- Tapping the word card also reveals the translation directly, without requiring the input.
- Enter submits the answer; an empty input is not accepted.
- The old "Показать перевод" button is removed.
- With Active Recall disabled, only "Не знаю" and "Знаю" rating buttons are shown.
- The dictionary CSV export control remains removed as requested earlier.

Validation: JavaScript syntax and full automated tests are rerun below. Actual iPhone Safari rendering still requires device testing.


### Batch26.31.2 verification results
- Automated Python tests: 18 passed, 0 failed, 0 errors.
- JavaScript syntax: all 3 inline script blocks passed `node --check`.
- ZIP integrity: verified after packaging.
- iPhone Safari visual test: not available in this environment.


## Batch26.31.3 — strict Active Recall / inactive mode separation

Clarified and enforced the two distinct modes:
- Active Recall OFF: only the two rating buttons, "Не знаю" and "Знаю".
- Active Recall ON: translation input with "Проверить", plus "Не знаю". The "Знаю" rating is hidden.
- If the user taps the word card to reveal its translation while Active Recall is ON, the mode-specific controls remain unchanged: the input/check area and "Не знаю" remain; "Знаю" does not appear.
- After revealing the answer in Active Recall, the input and check action are disabled to prevent duplicate submission, but the control layout remains stable.

Validation: 20 Python tests passed; all 3 inline JavaScript blocks passed `node --check`. ZIP integrity checked. iPhone Safari visual testing remains outstanding.


## Batch26.31.4 — single Active Recall switch and simplified mobile controls

Clarified the two states of the original single Active Recall toggle:
- OFF: only the original two rating buttons, "Знаю" and "Не знаю".
- ON: one translation input and "Не знаю". Removed the additional "Проверить" button to avoid presenting a second action row. On iPhone, the user can submit from the keyboard's Enter/Go key; tapping the word card reveals the translation.
- The original single toggle remains; there is no second Active Recall control.
- Bumped the Service Worker cache key so iPhone/PWA clients request the updated interface rather than reusing the previous cached HTML.

Automated checks: see current test run. Real iPhone Safari interaction/visual QA cannot be performed in this environment and must be confirmed on-device after deployment.


## Batch26.31.5 — Active Recall input visibility fix

Root cause found: an older CSS rule (`#recallEntry{display:none!important}`) was overriding the element's `hidden` state logic, so the answer field existed in the HTML but remained invisible. Removed the conflicting rule and added explicit mode-aware visibility.

Changes:
- Active Recall ON now visibly displays the translation input, a "Проверить" button, and "Не знаю".
- Active Recall OFF still displays only "Знаю" and "Не знаю".
- Added an explicit touch-friendly submit button for iPhone; Enter on the keyboard also submits.
- Input uses a 16px font on mobile to avoid Safari auto-zoom.
- The mode switch remains unchanged.
