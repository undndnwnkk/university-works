from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from knn import (KNNClassifier, MedianImputer, StandardScaler,
                 classification_metrics, confusion_matrix, one_hot,
                 train_test_split)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "diabetes.csv"
FIG = ROOT / "figures"
RESULTS = ROOT / "results.md"
TARGET = "Outcome"
SEED = 42
ZERO_AS_NAN = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
K_VALUES = [1, 3, 5, 7, 10, 15, 25]
N_RANDOM = 4
FIXED = ["Glucose", "BMI", "Age", "Pedigree"]
COLORS = {0: "#4C72B0", 1: "#C44E52"}

out = []


def md_table(df, floatfmt="{:.4f}"):
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join([""] + cols) + " |",
             "|" + "---|" * (len(cols) + 1)]
    for idx, *row in df.itertuples():
        cells = [floatfmt.format(v) if isinstance(v, (float, np.floating))
                 else str(v) for v in row]
        lines.append("| " + " | ".join([str(idx)] + cells) + " |")
    return "\n".join(lines)


def log(text=""):
    print(text)
    out.append(text)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)


def load():
    df = pd.read_csv(DATA)
    log("# Результаты лабораторной работы №4\n")
    log(f"Файл: `{DATA.relative_to(ROOT)}`, строк: {len(df)}, "
        f"столбцов: {df.shape[1]}\n")
    return df


def statistics(df):
    log("## Статистика по исходному датасету\n")
    stats = df.describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95]).T
    log(md_table(stats, "{:.2f}") + "\n")

    counts = df[TARGET].value_counts().sort_index()
    log(f"Классы `{TARGET}`: 0 (нет диабета) — {counts[0]}, "
        f"1 (диабет) — {counts[1]} ({counts[1] / len(df):.1%})\n")

    zeros = (df[ZERO_AS_NAN] == 0).sum()
    log("Нулевые значения в признаках, где ноль физиологически невозможен:\n")
    log(md_table(zeros.to_frame("нулей").assign(
        доля=lambda t: t["нулей"] / len(df)), "{:.3f}") + "\n")

    fig, ax = plt.subplots(figsize=(12, 3.4))
    ax.axis("off")
    t = ax.table(cellText=stats.round(2).values, rowLabels=stats.index,
                 colLabels=stats.columns, loc="center", cellLoc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    t.scale(1, 1.4)
    ax.set_title("Описательная статистика (исходные данные)")
    save(fig, "01_stats_table.png")

    feats = [c for c in df.columns if c != TARGET]
    fig, axes = plt.subplots(2, 4, figsize=(15, 7))
    for ax, col in zip(axes.flat, feats):
        for c in (0, 1):
            ax.hist(df.loc[df[TARGET] == c, col], bins=25, alpha=0.6,
                    color=COLORS[c], label=f"Outcome = {c}")
        ax.axvline(df[col].mean(), color="black", lw=1.5, label="среднее")
        ax.axvline(df[col].median(), color="#55A868", lw=1.5, ls="--",
                   label="медиана")
        ax.set_title(col)
    axes.flat[0].legend(fontsize=8)
    fig.suptitle("Распределения признаков по классам")
    save(fig, "02_histograms.png")

    fig, ax = plt.subplots(figsize=(11, 4.5))
    z = (df[feats] - df[feats].mean()) / df[feats].std()
    ax.boxplot([z[c] for c in feats])
    ax.set_xticks(range(1, len(feats) + 1), feats, rotation=20)
    ax.set_ylabel("z-оценка")
    ax.set_title("Ящики с усами (после z-нормировки, точки — выбросы за 1.5·IQR)")
    ax.grid(axis="y", alpha=0.3)
    save(fig, "03_boxplots.png")

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    axes[0].bar(["0 — нет", "1 — диабет"], counts.values,
                color=[COLORS[0], COLORS[1]])
    for i, v in enumerate(counts.values):
        axes[0].text(i, v + 5, str(v), ha="center")
    axes[0].set_title("Баланс классов")
    axes[0].set_ylim(0, counts.max() * 1.12)
    means = df.groupby(TARGET)[feats].mean().T
    norm = means.div(df[feats].mean(), axis=0)
    norm.plot.bar(ax=axes[1], color=[COLORS[0], COLORS[1]], rot=30)
    axes[1].axhline(1, color="black", lw=0.8)
    axes[1].set_ylim(0, 1.5)
    axes[1].legend(title=TARGET, loc="upper right")
    axes[1].set_title("Среднее по классу / общее среднее")
    axes[2].bar(zeros.index, zeros.values, color="#8172B2")
    for i, v in enumerate(zeros.values):
        axes[2].text(i, v + 5, str(v), ha="center")
    axes[2].set_title("Нули, трактуемые как пропуски")
    axes[2].set_ylim(0, zeros.max() * 1.12)
    axes[2].tick_params(axis="x", rotation=20)
    save(fig, "04_classes_and_missing.png")


def preprocess(df):
    log("## Предобработка\n")
    df = df.copy()
    df[ZERO_AS_NAN] = df[ZERO_AS_NAN].replace(0, np.nan)
    n_nan = int(df.isna().sum().sum())
    log(f"- Нули в {', '.join(f'`{c}`' for c in ZERO_AS_NAN)} заменены на "
        f"пропуски (NaN): всего {n_nan} пропущенных значений.")

    dups = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    log(f"- Полных дубликатов: {dups}, строк осталось: {len(df)}.")

    cat_cols = [c for c in df.columns if df[c].dtype == object]
    df = one_hot(df, cat_cols)
    log(f"- Категориальных признаков: {len(cat_cols)}. Все признаки "
        "числовые, целевая переменная уже закодирована 0/1; при наличии "
        "строковых столбцов применялось бы one-hot кодирование.")
    return df


def split_and_scale(df):
    feats = [c for c in df.columns if c != TARGET]
    x = df[feats].to_numpy(float)
    y = df[TARGET].to_numpy(int)
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.2, seed=SEED)
    tr = pd.DataFrame(x_tr, columns=feats)
    te = pd.DataFrame(x_te, columns=feats)
    imp = MedianImputer().fit(tr)
    tr, te = imp.transform(tr), imp.transform(te)
    log("- Пропуски заполнены медианами, посчитанными по обучающей выборке:\n")
    log(md_table(imp.medians_[ZERO_AS_NAN].to_frame("медиана"), "{:.2f}")
        + "\n")
    scaler = StandardScaler().fit(tr.to_numpy())
    a = pd.DataFrame(scaler.transform(tr.to_numpy()), columns=feats)
    b = pd.DataFrame(scaler.transform(te.to_numpy()), columns=feats)
    log("- Масштабирование: z-score, μ и σ по обучающей выборке.")
    log(f"- Стратифицированное разбиение 80/20 (seed={SEED}): обучающая "
        f"{len(y_tr)} строк ({y_tr.mean():.1%} класса 1), тестовая "
        f"{len(y_te)} ({y_te.mean():.1%} класса 1).\n")

    full = pd.concat([tr, te], ignore_index=True)
    full[TARGET] = np.concatenate([y_tr, y_te])
    stats = full.drop(columns=TARGET).describe(
        percentiles=[0.05, 0.25, 0.5, 0.75, 0.95]).T
    log("Статистика после заполнения пропусков:\n")
    log(md_table(stats, "{:.2f}") + "\n")
    return feats, a, b, y_tr, y_te, full


def visualize(full):
    corr = full.corr()
    fig, ax = plt.subplots(figsize=(8, 7))
    im = ax.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=40, ha="right")
    ax.set_yticks(range(len(corr)), corr.columns)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center",
                    fontsize=8)
    fig.colorbar(im)
    ax.set_title("Корреляционная матрица (после заполнения пропусков)")
    save(fig, "05_correlation.png")
    log("Корреляция признаков с `Outcome`:\n")
    c = corr[TARGET].drop(TARGET).sort_values(key=abs, ascending=False)
    log(md_table(c.to_frame("r")) + "\n")

    views = [("Glucose", "BMI", "Age"), ("Glucose", "Insulin", "Pedigree"),
             ("BloodPressure", "SkinThickness", "Pregnancies")]
    fig = plt.figure(figsize=(18, 6))
    for i, (fx, fy, fz) in enumerate(views, 1):
        ax = fig.add_subplot(1, 3, i, projection="3d")
        for cl in (0, 1):
            s = full[full[TARGET] == cl]
            ax.scatter(s[fx], s[fy], s[fz], s=10, alpha=0.6, color=COLORS[cl],
                       label=f"Outcome = {cl}")
        ax.set_xlabel(fx)
        ax.set_ylabel(fy)
        ax.set_zlabel(fz)
        ax.view_init(elev=20, azim=-60)
        ax.set_title(f"{fx} × {fy} × {fz}")
    fig.axes[0].legend()
    fig.suptitle("3D-визуализация признаков (после заполнения пропусков), цвет — класс")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(FIG / "06_3d.png", dpi=150)
    plt.close(fig)


def evaluate(a, b, y_tr, y_te, feats, cols):
    idx = [feats.index(f) for f in cols]
    rows, cms = {}, {}
    for k in K_VALUES:
        model = KNNClassifier(k).fit(a.to_numpy()[:, idx], y_tr)
        pred = model.predict(b.to_numpy()[:, idx])
        rows[k] = classification_metrics(y_te, pred)
        cms[k] = confusion_matrix(y_te, pred)
    return pd.DataFrame(rows).T, cms


def cross_val(a, y_tr, feats, cols, folds=5, ks=K_VALUES):
    idx = [feats.index(f) for f in cols]
    x = a.to_numpy()[:, idx]
    order = np.random.default_rng(SEED).permutation(len(y_tr))
    parts = np.array_split(order, folds)
    res = {}
    for k in ks:
        acc = []
        for i in range(folds):
            val = parts[i]
            trn = np.concatenate([parts[j] for j in range(folds) if j != i])
            m = KNNClassifier(k).fit(x[trn], y_tr[trn])
            acc.append(np.mean(m.predict(x[val]) == y_tr[val]))
        res[k] = float(np.mean(acc))
    return pd.Series(res)


def plot_cms(cms, title, name):
    fig, axes = plt.subplots(2, 4, figsize=(12, 7))
    axes = axes.ravel()
    for ax in list(axes)[len(cms):]:
        ax.axis("off")
    for n, (ax, (k, cm)) in enumerate(zip(axes, cms.items())):
        ax.imshow(cm, cmap="Blues", vmin=0, vmax=110)
        for i in range(2):
            for j in range(2):
                ax.text(j, i, cm[i, j], ha="center", va="center",
                        color="white" if cm[i, j] > 60 else "black",
                        fontsize=12)
        ax.set_xticks([0, 1], ["0", "1"])
        ax.set_yticks([0, 1], ["0", "1"])
        ax.set_xlabel("предсказано")
        if n % 4 == 0:
            ax.set_ylabel("факт")
        ax.set_title(f"k = {k}")
    fig.suptitle(title)
    save(fig, name)


def run_models(a, b, y_tr, y_te, feats):
    rng = np.random.default_rng(SEED)
    random_cols = sorted(rng.choice(feats, size=N_RANDOM, replace=False),
                         key=feats.index)
    models = {
        "Модель 1 — случайные признаки": random_cols,
        "Модель 2 — фиксированные признаки": FIXED,
        "Справочно — все признаки": feats,
    }
    results = {}
    for i, (name, cols) in enumerate(models.items(), 1):
        table, cms = evaluate(a, b, y_tr, y_te, feats, cols)
        cv = cross_val(a, y_tr, feats, cols)
        results[name] = dict(cols=cols, table=table, cms=cms, cv=cv)
        log(f"## {name}\n")
        log(f"Признаки: {', '.join(f'`{c}`' for c in cols)}\n")
        show = table[["accuracy", "precision", "recall", "f1",
                      "tn", "fp", "fn", "tp"]].copy()
        show.insert(0, "CV acc (train)", cv)
        show[["tn", "fp", "fn", "tp"]] = show[["tn", "fp", "fn", "tp"]].astype(int)
        show.index = [f"k = {k}" for k in show.index]
        log(md_table(show) + "\n")
        best_k = int(cv.idxmax())
        log(f"Лучшее k по 5-кратной кросс-валидации на обучающей выборке: "
            f"**k = {best_k}**, accuracy на тесте = "
            f"{table.loc[best_k, 'accuracy']:.4f}\n")
        results[name]["best_k"] = best_k
        if i <= 2:
            plot_cms(cms, f"{name}: матрицы ошибок на тесте",
                     f"{6 + i:02d}_confusion_model{i}.png")
    return results


def plot_metrics(results):
    names = list(results)[:2]
    fig, axes = plt.subplots(1, 4, figsize=(18, 4), sharey=False)
    for ax, metric in zip(axes, ["accuracy", "precision", "recall", "f1"]):
        for name, color in zip(names, ["#DD8452", "#4C72B0"]):
            t = results[name]["table"]
            ax.plot(t.index, t[metric], marker="o", color=color,
                    label=name.split(" — ")[0])
        t = results["Справочно — все признаки"]["table"]
        ax.plot(t.index, t[metric], ls="--", color="gray", label="все признаки")
        ax.set_xticks(K_VALUES)
        ax.set_xlabel("k")
        ax.set_title(metric)
        ax.grid(alpha=0.3)
    axes[0].legend()
    fig.suptitle("Метрики на тестовой выборке в зависимости от k")
    save(fig, "09_metrics_vs_k.png")


def subsets_experiment(a, b, y_tr, y_te, feats, results):
    log("## Все наборы из 4 признаков\n")
    k = results["Модель 2 — фиксированные признаки"]["best_k"]
    rows = []
    for cols in combinations(feats, N_RANDOM):
        idx = [feats.index(f) for f in cols]
        m = KNNClassifier(k).fit(a.to_numpy()[:, idx], y_tr)
        test = float(np.mean(m.predict(b.to_numpy()[:, idx]) == y_te))
        cv = float(cross_val(a, y_tr, feats, list(cols), ks=[k]).iloc[0])
        rows.append((", ".join(cols), cv, test, "Glucose" in cols,
                     frozenset(cols)))
    df = pd.DataFrame(rows, columns=["признаки", "accuracy", "test",
                                     "glucose", "set"])
    df = df.sort_values("accuracy", ascending=False).reset_index(drop=True)
    is1 = df["set"] == frozenset(results["Модель 1 — случайные признаки"]["cols"])
    is2 = df["set"] == frozenset(FIXED)
    rank1 = int(df.index[is1][0]) + 1
    rank2 = int(df.index[is2][0]) + 1
    with_g = df.loc[df["glucose"], "accuracy"]
    without_g = df.loc[~df["glucose"], "accuracy"]
    log(f"Перебраны все C(8, 4) = {len(df)} наборов при k = {k}, "
        "ранжирование по accuracy 5-кратной кросс-валидации на обучающей "
        "выборке. "
        f"Модель 1 на {rank1}-м месте, модель 2 на {rank2}-м.\n")
    log(f"Среднее CV-accuracy наборов с `Glucose`: {with_g.mean():.4f} "
        f"(n = {len(with_g)}), без `Glucose`: {without_g.mean():.4f} "
        f"(n = {len(without_g)}).\n")
    top = df.head(5).set_index("признаки")[["accuracy", "test"]].rename(
        columns={"accuracy": "CV acc (train)", "test": "accuracy (test)"})
    log("Пять лучших наборов:\n")
    log(md_table(top) + "\n")

    fig, ax = plt.subplots(figsize=(10, 4))
    bins = np.linspace(df["accuracy"].min() - 0.01, df["accuracy"].max() + 0.01, 25)
    ax.hist(with_g, bins=bins, alpha=0.7, color="#55A868", label="с Glucose")
    ax.hist(without_g, bins=bins, alpha=0.7, color="#8172B2", label="без Glucose")
    acc1 = df.loc[is1, "accuracy"].iloc[0]
    acc2 = df.loc[is2, "accuracy"].iloc[0]
    ax.axvline(acc1, color="#DD8452", lw=2, label=f"модель 1 ({acc1:.3f})")
    ax.axvline(acc2, color="#4C72B0", lw=2, ls="--",
               label=f"модель 2 ({acc2:.3f})")
    ax.set_xlabel("accuracy 5-кратной кросс-валидации (обучающая выборка)")
    ax.set_ylabel("число наборов")
    ax.set_title(f"Accuracy всех 70 наборов из 4 признаков (k = {k})")
    ax.legend()
    save(fig, "10_subsets.png")
    return df


def summary(results):
    log("## Сводка\n")
    rows = {}
    for name, r in results.items():
        k = r["best_k"]
        t = r["table"].loc[k]
        rows[name] = {"признаки": ", ".join(r["cols"]) if len(r["cols"]) < 8
                      else "все 8", "k*": str(k), "accuracy": t["accuracy"],
                      "precision": t["precision"], "recall": t["recall"],
                      "f1": t["f1"]}
    log(md_table(pd.DataFrame(rows).T) + "\n")


def main():
    FIG.mkdir(exist_ok=True)
    df = load()
    statistics(df)
    df = preprocess(df)
    feats, a, b, y_tr, y_te, full = split_and_scale(df)
    visualize(full)
    results = run_models(a, b, y_tr, y_te, feats)
    plot_metrics(results)
    subsets_experiment(a, b, y_tr, y_te, feats, results)
    summary(results)
    RESULTS.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"\nСохранено: {RESULTS.name}, графики в {FIG.name}/")


if __name__ == "__main__":
    main()
