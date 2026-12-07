# Лабораторная работа №4 — метод k-ближайших соседей

Классификатор k-NN на датасете Pima Indians Diabetes (вариант для нечётного
номера в группе). Евклидово расстояние, голосование k ближайших соседей;
из библиотек используются только NumPy и Pandas (matplotlib — для графиков).

## Состав

- `knn.py` — `KNNClassifier`, стратифицированное разбиение, z-нормировка,
  заполнение пропусков медианой, one-hot, матрица ошибок, метрики;
- `main.py` — статистика и графики (включая 3D), предобработка, модели 1 и 2
  при k = 1, 3, 5, 7, 10, 15, 25, кросс-валидация, перебор всех наборов
  из 4 признаков; пишет `results.md` и `figures/`;
- `test_knn.py` — 10 тестов;
- `data/diabetes.csv` — датасет (распакован из `archive (4).zip`);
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

## Результаты (тест, 154 объекта)

| Модель | Признаки | k (CV) | CV acc | Accuracy | Recall | F1 |
|---|---|---|---|---|---|---|
| 1 | Pregnancies, SkinThickness, Insulin, Pedigree (случайно) | 25 | 0.681 | 0.740 | 0.407 | 0.524 |
| 2 | Glucose, BMI, Age, Pedigree (заранее) | 10 | **0.766** | 0.734 | 0.556 | 0.594 |
| 2 | то же, лучший k на тесте | 15 | 0.762 | **0.786** | **0.611** | **0.667** |
