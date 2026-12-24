## Запустить программу в интерактивном режиме
```bash
.venv/bin/python main.py scenes/room.json
```
Появится приглашение `lab5>` — дальше вводятся команды из разделов ниже.

## Другие сцены
```bash
.venv/bin/python main.py scenes/outdoor.json     # улица: солнце, шахматный пол
.venv/bin/python main.py scenes/materials.json   # 5 шаров из разных материалов
.venv/bin/python main.py scenes/test_plane.json  # плоскость + лампа (для проверки формулой)
.venv/bin/python main.py scenes/test_shadow.json # куб + лампа (для проверки тени)
```
Без указания сцены открывается `scenes/room.json`.

## Сразу построить картинку и выйти (без интерактива)
```bash
.venv/bin/python main.py scenes/room.json --render
```

## Поменять параметры прямо из командной строки и построить
```bash
.venv/bin/python main.py scenes/room.json --set render.spp=4 --set camera.width=500 --set camera.height=500 --render
```
Формат: `--set путь=значение`, флагов `--set` может быть сколько угодно.

## Выполнить команды из файла (ввод из файла с тестовыми данными)
```bash
.venv/bin/python main.py scenes/room.json --commands tests/demo_commands.txt
```
В файле — по одной команде `lab5>` на строку (без `lab5>`).

## Только сравнить скорость способов поиска пересечений
```bash
.venv/bin/python main.py scenes/room.json --bench 20000
```

## Открыть готовую картинку
```bash
xdg-open output/room.png
xdg-open output/room.ppm
```

## Выйти из программы
```
lab5> quit
```
(или `exit`, `q`, или Ctrl+D)

---

# 2. Посмотреть параметры

## Список всех команд
```
lab5> help
```

## Показать всю сцену
```
lab5> show
```

## Показать только один раздел
```
lab5> show camera
lab5> show render
lab5> show materials
lab5> show objects
lab5> show lights
```
Вывод выглядит как `lights.0.intensity = [3.0, 2.8, 2.5]` — левая часть и есть **путь**, который потом пишется в `set`.

## Номера объектов и источников в `room.json`
| Путь | Что это |
|---|---|
| `objects.0` | пол |
| `objects.1` | потолок |
| `objects.2` | задняя стена |
| `objects.3` | левая (красная) стена |
| `objects.4` | правая (зелёная) стена |
| `objects.5` | зеркальный параллелепипед |
| `objects.6` | стеклянный шар |
| `objects.7` | узел из OBJ-файла |
| `lights.0` | тёплая лампа на потолке |
| `lights.1` | синяя лампа справа |

Материалы: `white`, `floor`, `red`, `green`, `mirror`, `glass`, `plastic`.

---

# 3. Построить картинку

## Построить изображение
```
lab5> render
```
Печатает время, число лучей, максимальную и среднюю яркость, на что нормировали, и куда сохранено.

## Сохранить картинку под другим именем (чтобы не затереть прошлую)
```
lab5> set render.output "output/my_picture"
lab5> render
```
Получится `output/my_picture.ppm` и `output/my_picture.png`.

## Узнать абсолютную яркость в пикселе (x — столбец, y — строка, от левого верхнего угла)
```
lab5> probe 300 450
```
Ответ в Вт/(ср·м²) для R, G, B — это значение **до** нормировки и гаммы.

---

# 4. Камера

## Подвинуть камеру
```
lab5> set camera.position [1.5,1.4,3.2]
```

## Повернуть камеру (куда она смотрит)
```
lab5> set camera.look_at [0,0.6,0]
```

## Наклонить камеру (поменять «верх»)
```
lab5> set camera.up [0.2,1,0]
```

## Приблизить / отдалить (угол обзора в градусах: меньше — ближе)
```
lab5> set camera.fov 25
lab5> set camera.fov 60
```

## Поменять разрешение
```
lab5> set camera.width 1000
lab5> set camera.height 1000
```
По заданию от 500×500 до 1000×1000. Для быстрых проб можно 200×200.

## Вернуть камеру как была (room.json)
```
lab5> set camera.position [0,1,3.7]
lab5> set camera.look_at [0,0.95,0]
lab5> set camera.fov 40
```

---

# 5. Источники света

## Сделать лампу ярче / тусклее
```
lab5> set lights.0.intensity [6,6,6]
lab5> set lights.0.intensity [1,1,1]
```
Для точечного источника это сила излучения I₀ (Вт/ср) по R, G, B. Чтобы разница была видна, поставь
нормировку `fixed` (см. раздел 8): при `mean`/`max` общая яркость картинки подгоняется автоматически.

## Поменять цвет лампы
```
lab5> set lights.0.intensity [4,2,1]
```
или отдельным множителем цвета:
```
lab5> set lights.0.color [1,0.6,0.3]
```

## Передвинуть лампу (тени переедут)
```
lab5> set lights.0.position [-0.5,1.9,0.5]
```

## Повернуть ось лампы (куда она светит сильнее всего — диаграмма Ламберта)
```
lab5> set lights.0.direction [0.5,-1,0]
```

## Выключить ламбертовскую диаграмму (светит одинаково во все стороны)
```
lab5> set lights.0.lambert false
```
Включить обратно: `set lights.0.lambert true`.

## Выключить лампу
```
lab5> set lights.1.intensity [0,0,0]
```

## Добавить новый точечный источник
```
lab5> set lights.2 {"type": "point", "position": [-0.6,1.5,0.8], "direction": [0.5,-1,-0.5], "intensity": [1,2,1], "lambert": true}
```
Номер — следующий по порядку (в `room.json` уже есть 0 и 1, значит новый — 2).

## Добавить параллельный источник (как солнце)
```
lab5> set lights.2 {"type": "directional", "direction": [-1,-1,-1], "irradiance": [1,1,1]}
```
`direction` — куда летят лучи, `irradiance` — освещённость E₀ (Вт/м²).
В `room.json` комната закрыта потолком, поэтому солнце лучше показывать в `outdoor.json`.

## Поменять направление / силу солнца (outdoor.json)
```
lab5> set lights.0.direction [0.6,-1,-0.2]
lab5> set lights.0.irradiance [4,4,4]
```

## Удалить источник
```
lab5> set lights.2 null
```

---

# 6. Материалы

Параметры материала:
| Параметр | Что значит |
|---|---|
| `kd` | диффузное отражение (Ламберт), цвет матовой поверхности |
| `ks` | сила блика (Фонг / Блинн–Фонг) |
| `shininess` | показатель блеска n: больше — блик меньше и острее |
| `model` | `"phong"` или `"blinn"` |
| `kr` | зеркальное отражение |
| `kt` | пропускание (прозрачность) |
| `ior` | показатель преломления (воздух 1, вода 1.33, стекло 1.5, алмаз 2.42) |
| `kdt` | диффузное пропускание (матовая бумага, свет сзади) |

Все коэффициенты задаются тройкой `[R,G,B]` или одним числом. Сумма `kd+ks+kr+kt+kdt` не должна быть больше 1.

## Поменять цвет матовой стены
```
lab5> set materials.red.kd [0.1,0.2,0.8]
```

## Поменять показатель преломления стекла (стекло → вода)
```
lab5> set materials.glass.ior 1.33
```
С `ior 1.0` луч не преломляется — шар почти пропадает (остаются блик и слабое отражение).

## Переключить модель блика Фонг ↔ Блинн–Фонг
```
lab5> set materials.plastic.model "phong"
lab5> set materials.plastic.model "blinn"
```

## Сделать блик меньше и острее / шире
```
lab5> set materials.plastic.shininess 300
lab5> set materials.plastic.shininess 10
```

## Сделать зеркало хуже (тусклее)
```
lab5> set materials.mirror.kr [0.5,0.5,0.5]
```

## Сделать зеркало цветным (как медь)
```
lab5> set materials.mirror.kr [0.9,0.5,0.3]
```

## Сделать поверхность матовой + немного зеркальной
```
lab5> set materials.floor.kr [0.2,0.2,0.2]
lab5> set materials.floor.kd [0.5,0.5,0.5]
```

## Добавить новый материал
```
lab5> set materials.gold {"kd": [0.3,0.2,0.05], "ks": [0.5,0.4,0.1], "shininess": 50, "model": "phong", "kr": [0.1,0.08,0.02]}
```

## Поменять материал у объекта
```
lab5> set objects.7.material "gold"
lab5> set objects.6.material "mirror"
```

---

# 7. Объекты

## Передвинуть объект
```
lab5> set objects.6.position [0.3,0.32,0.4]
```

## Повернуть объект (углы в градусах вокруг X, Y, Z)
```
lab5> set objects.5.rotate [0,45,0]
```

## Изменить размер
```
lab5> set objects.6.radius 0.2
lab5> set objects.5.size [0.4,1.6,0.4]
lab5> set objects.7.scale 0.18
```
`radius` — у сферы, `size` — у параллелепипеда, `scale` — у любого объекта (в том числе OBJ).

## Сделать сферу более / менее гладкой (больше / меньше треугольников)
```
lab5> set objects.6.subdiv 2
lab5> set objects.6.subdiv 5
```
`subdiv` = s даёт 20·4^s треугольников (s=4 → 5120).

## Показать «гранёную» сферу (выключить сглаженные нормали)
```
lab5> set objects.6.smooth false
```

## Добавить шар
```
lab5> set objects.8 {"type": "sphere", "radius": 0.2, "subdiv": 3, "position": [0.5,0.2,0.6], "smooth": true, "material": "mirror"}
```

## Добавить параллелепипед
```
lab5> set objects.8 {"type": "box", "size": [0.3,0.3,0.3], "position": [0.4,0.15,0.5], "rotate": [0,30,0], "material": "red"}
```

## Добавить прямоугольник (4 вершины по кругу)
```
lab5> set objects.8 {"type": "quad", "points": [[-0.5,0.01,0.2],[0,0.01,0.2],[0,0.01,0.7],[-0.5,0.01,0.7]], "material": "green"}
```

## Добавить шахматную доску
```
lab5> set objects.8 {"type": "checker", "cells": 8, "size": 1.5, "position": [0,0.01,0], "materials": ["white", "red"]}
```

## Добавить модель из OBJ-файла
```
lab5> set objects.8 {"type": "obj", "file": "../models/knot.obj", "scale": 0.15, "position": [-0.5,0.3,0.6], "smooth": true, "material": "gold"}
```
Путь к файлу считается от папки, где лежит сцена (`scenes/`), поэтому `../models/...`.

## Удалить объект
```
lab5> set objects.8 null
```

---

# 8. Настройки рендера

## Антиалиасинг: число лучей на пиксель
```
lab5> set render.spp 1      # без антиалиасинга, видна «лесенка»
lab5> set render.spp 4      # быстро и прилично
lab5> set render.spp 16     # красиво, для отчёта
```
Лучше квадраты чисел (1, 4, 9, 16, 25) — тогда пиксель делится на сетку k×k.

## Глубина трассировки (сколько раз луч может отразиться / преломиться)
```
lab5> set render.max_depth 0    # только прямое освещение: зеркала и стекло тёмные
lab5> set render.max_depth 1    # одно отражение
lab5> set render.max_depth 6    # по умолчанию
```

## Режим трассировки
```
lab5> set render.mode "split"   # луч делится на отражённый + преломлённый (без шума)
lab5> set render.mode "path"    # случайно выбирается одно продолжение (Монте-Карло, шум)
```

## Способ поиска пересечений
```
lab5> set render.backend "embree"   # готовая библиотека Intel Embree
lab5> set render.backend "bvh"      # своя ускоряющая структура BVH
lab5> set render.backend "brute"    # полный перебор (очень медленно, только на маленьком разрешении)
```

## Нормировка (перевод абсолютных яркостей в 0..1)
```
lab5> set render.normalize "max"     # делим на максимальную яркость
lab5> set render.normalize "mean"    # средняя яркость станет 0.5
lab5> set render.normalize "fixed"   # делим на заданное число:
lab5> set render.norm_value 0.2
```

## Гамма-коррекция
```
lab5> set render.gamma 2.2    # по заданию
lab5> set render.gamma 1.0    # без гаммы — тени слишком тёмные
```

## Цвет фона (яркость там, куда луч ни во что не попал)
```
lab5> set render.background [0.1,0.1,0.2]
```

## Другое случайное зерно (для режима path и джиттера антиалиасинга)
```
lab5> set render.seed 7
```

---

# 9. Скорость и проверка

## Сравнить перебор / свою BVH / Embree
```
lab5> bench 20000
```
Печатает время построения, скорость (млн лучей/с) и процент совпадения найденных треугольников с перебором.

## Полная проверка корректности (в терминале, не в `lab5>`)
```bash
.venv/bin/python verify.py
```
Результат: в консоли и в `output/verify.txt`, картинка тени с аналитическим контуром — `output/verify_shadow.png`.

## Перестроить все картинки и таблицы для отчёта
```bash
.venv/bin/python experiments.py
```
Займёт ~3 минуты, картинки сохраняются в `report/`.

## Перегенерировать OBJ-модель узла (кол-во сегментов и сторон)
```bash
.venv/bin/python make_models.py 400 24
```

---

# 10. Сохранить / загрузить сцену

## Сохранить текущую сцену со всеми изменениями
```
lab5> save scenes/my_scene.json
```
Сохраняй в папку `scenes/`, чтобы путь к OBJ (`../models/knot.obj`) остался правильным.

## Загрузить сцену
```
lab5> load scenes/my_scene.json
```

## Запустить сразу с сохранённой сценой
```bash
.venv/bin/python main.py scenes/my_scene.json
```

---

# 11. Готовые сценарии для защиты

## Быстрый показ (всё за ~3 с на рендер)
```
lab5> set camera.width 500
lab5> set camera.height 500
lab5> set render.spp 4
lab5> render
```

## «Покажите тени»: двигаем лампу
```
lab5> set lights.1.intensity [0,0,0]
lab5> set lights.0.position [0.7,1.9,0.7]
lab5> render
lab5> set lights.0.position [-0.7,1.9,-0.3]
lab5> render
```

## «Покажите, что работает своя BVH, а не только Embree»
```
lab5> set render.backend "bvh"
lab5> render
lab5> bench 20000
```

## «Покажите антиалиасинг»
```
lab5> set render.spp 1
lab5> set render.output "output/aa_off"
lab5> render
lab5> set render.spp 16
lab5> set render.output "output/aa_on"
lab5> render
```

## «Покажите Фонг и Блинн–Фонг»
```bash
.venv/bin/python main.py scenes/materials.json --set render.spp=4 --render
```
Второй шар — Фонг, третий — Блинн–Фонг, n у обоих 30.

## «Сделайте разрешение 1000×1000»
```
lab5> set camera.width 1000
lab5> set camera.height 1000
lab5> render
```

## «А если стекло заменить водой / алмазом?»
```
lab5> set materials.glass.ior 1.33
lab5> render
lab5> set materials.glass.ior 2.42
lab5> render
```

## «Отключите зеркала и стекло — что останется?»
```
lab5> set render.max_depth 0
lab5> render
```

---

# 12. Если что-то пошло не так

| Сообщение | Что делать |
|---|---|
| `Ошибка: ... проверьте путь и значение` | Опечатка в пути. Посмотри точные пути через `show`. Номер объекта/источника не больше, чем их количество. |
| `Неизвестная команда` | Набери `help`. |
| Рендер очень долгий | Уменьши `camera.width/height` или `render.spp`, проверь, что `render.backend` не `brute`. |
| Картинка белая / пересвеченная | `set render.normalize "mean"` или увеличь `render.norm_value`. |
| Картинка чёрная / тёмная | Проверь `lights.N.intensity` и `render.norm_value` (уменьши его) или поставь `normalize "mean"`. |
| Первый запуск ~10–15 с без рендера | Это `numba` компилирует функции, следующие запуски быстрее. |
| `embreex не установлен` | Программа сама переключится на свою BVH; поставить: `.venv/bin/pip install embreex`. |

Значения в `set` пишутся в формате JSON: числа — `0.5`, списки — `[1,2,3]`, объекты — `{"key": value}`,
`true`/`false`/`null`. Строки можно в кавычках (`"phong"`) или без (`phong`).
