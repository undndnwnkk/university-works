# Лабораторная работа №5 — деревья решений

Многоветвистое дерево решений (C4.5, критерий GainRatio = Gain / Split, как в теории курса) для бинарной
классификации студентов на успешных (GRADE ≥ 3, CC и выше) и неуспешных.
Датасет — Higher Education Students Performance Evaluation (вариант для
нечётного номера в группе). Метрики и ROC/PR-кривые реализованы вручную.

## Состав

- `report.ipynb` — **отчёт**: текст, код, таблицы и графики (статистика,
  целевая метрика, случайный отбор ⌊√31⌋ = 5 признаков, пример из методички,
  дерево, метрики, ROC/PR-кривые, исследование глубины, 200 случайных наборов);
- `tree.py` — Info(T), Info_X(T), Gain, Split, GainRatio, класс `Node`
  (потомки — словарь «значение → узел»), `DecisionTree`, стратифицированное
  разбиение, accuracy/precision/recall, ROC- и PR-кривые, AUC;
- `test_tree.py` — 13 тестов (в т. ч. пример из методички Outlook / Humidity / Windy);
- `data/students.csv` — датасет (распакован из zip);
- `REPORT.md` — краткое изложение.

## Запуск

```bash
jupyter lab report.ipynb   # отчёт (уже выполнен; Kernel → Restart & Run All пересчитает всё)
python3 -m unittest -v     # тесты
```

Пересчитать ноутбук из консоли:

```bash
jupyter nbconvert --to notebook --execute --inplace report.ipynb
```

## Результаты (тест, 43 студента)

Признаки: HighSchool, ParentStatus, ReadSci, Attendance, Course.

| Accuracy | Precision | Recall | AUC-ROC | AUC-PR |
|---|---|---|---|---|
| 0.674 | 0.765 | 0.565 | 0.761 | 0.827 |
