# Лабораторная работа №5 — деревья решений

Многоветвистое дерево решений (C4.5, критерий GainRatio = Gain / Split, как в теории курса) для бинарной
классификации студентов на успешных (GRADE ≥ 3, CC и выше) и неуспешных.
Датасет — Higher Education Students Performance Evaluation (вариант для
нечётного номера в группе). Метрики и ROC/PR-кривые реализованы вручную.

## Состав

- `tree.py` — энтропия, information gain, gain ratio, класс `Node`
  (потомки — словарь «значение → узел»), `DecisionTree`, стратифицированное
  разбиение, accuracy/precision/recall, ROC- и PR-кривые, AUC;
- `main.py` — статистика и графики, целевая метрика, случайный отбор
  ⌊√31⌋ = 5 признаков, обучение, оценка, исследование глубины,
  200 случайных наборов признаков; пишет `results.md` и `figures/`;
- `test_tree.py` — 13 тестов (в т. ч. пример из методички Outlook / Humidity / Windy);
- `data/students.csv` — датасет (распакован из zip);
- `report/report.pdf` — отчёт (исходник `report/report.html`);
- `REPORT.md` — краткое изложение.

## Запуск

```bash
python3 main.py           # results.md + figures/
python3 -m unittest -v    # тесты
```

PDF отчёта пересобирается так:

```bash
cd report && google-chrome --headless=new --no-pdf-header-footer \
  --allow-file-access-from-files --print-to-pdf=report.pdf "file://$PWD/report.html"
```

## Результаты (тест, 43 студента)

Признаки: HighSchool, ParentStatus, ReadSci, Attendance, Course.

| Accuracy | Precision | Recall | AUC-ROC | AUC-PR |
|---|---|---|---|---|
| 0.674 | 0.765 | 0.565 | 0.761 | 0.827 |
