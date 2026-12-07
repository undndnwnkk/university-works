# Лабораторная работа №6 — логистическая регрессия

Логистическая регрессия «с нуля» на датасете Pima Indians Diabetes
(тот же, что в лабораторной №4). Три метода оптимизации: градиентный спуск,
мини-пакетный стохастический градиентный спуск, метод Ньютона. Из библиотек —
только NumPy и Pandas (matplotlib — для графиков).

## Состав

- `logreg.py` — `sigmoid`, `log_loss`, `solve_gauss`,
  `LogisticRegression(lr, n_iter, method)` (gd / sgd / newton),
  разбиение, нормировка, заполнение медианой, one-hot, метрики;
- `main.py` — статистика и графики, предобработка, перебор
  3 метода × 6 learning rate × 8 значений числа итераций = 144 модели
  (метрики на тесте + 5-кратная кросс-валидация), итоговая модель;
  пишет `results.md` и `figures/` (работает ~2 минуты);
- `test_logreg.py` — 11 тестов (численная проверка градиента, совпадение
  оптимумов трёх методов и др.);
- `data/diabetes.csv` — датасет (распакован из `archive (4).zip`);
- `report/report.pdf` — отчёт (исходник `report/report.html`);
- `REPORT.md` — краткое изложение.

`titanic.zip` не используется (выбран датасет о диабете).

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

## Результаты

Все сошедшиеся модели (train log loss = 0.4635) дают на тесте одинаковые метрики:
accuracy 0.773, precision 0.744, recall 0.537, F1 0.624.

| Метод | Хорошие α | Итераций до сходимости |
|---|---|---|
| Ньютон | 1 | 5 |
| Градиентный спуск | 0.5–2 | 50–100 |
| SGD (батч 32) | 0.01–0.1 | 50–500 эпох |
