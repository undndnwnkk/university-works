from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from logreg import (LogisticRegression, MedianImputer, StandardScaler,
                    classification_metrics, log_loss, one_hot, sigmoid,
                    train_test_split)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "diabetes.csv"
FIG = ROOT / "figures"
RESULTS = ROOT / "results.md"
TARGET = "Outcome"
SEED = 42
ZERO_AS_NAN = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
METHODS = {"gd": "Градиентный спуск", "sgd": "Стохастический ГС (батч 32)",
           "newton": "Метод Ньютона"}
LRS = [0.001, 0.01, 0.1, 0.5, 1.0, 2.0]
ITERS = [1, 5, 10, 50, 100, 500, 1000, 5000]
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
    log("# Результаты лабораторной работы №6\n")
    log(f"Файл: `{DATA.relative_to(ROOT)}`, строк: {len(df)}, "
        f"столбцов: {df.shape[1]}\n")
    return df


def statistics(df):
    log("## Статистика по исходному датасету\n")
    stats = df.describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95]).T
    log(md_table(stats, "{:.2f}") + "\n")
    counts = df[TARGET].value_counts().sort_index()
    log(f"Классы `{TARGET}`: 0 — {counts[0]}, 1 — {counts[1]} "
        f"({counts[1] / len(df):.1%})\n")
    zeros = (df[ZERO_AS_NAN] == 0).sum()
    log("Нули, которые физиологически невозможны (пропуски):\n")
    log(md_table(zeros.to_frame("нулей")) + "\n")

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
        ax.hist(df[col], bins=25, color="#4C72B0", edgecolor="white")
        q = df[col].quantile([0.25, 0.5, 0.75])
        ax.axvline(df[col].mean(), color="#C44E52", lw=2, label="среднее")
        ax.axvline(q[0.5], color="#55A868", lw=2, ls="--", label="медиана")
        ax.axvspan(q[0.25], q[0.75], color="#55A868", alpha=0.12,
                   label="Q1–Q3")
        ax.set_title(col)
    axes.flat[0].legend(fontsize=8)
    fig.suptitle("Гистограммы признаков (исходные данные)")
    save(fig, "02_histograms.png")

    fig, axes = plt.subplots(1, 2, figsize=(14, 4.5),
                             gridspec_kw={"width_ratios": [3, 1]})
    z = (df[feats] - df[feats].mean()) / df[feats].std()
    axes[0].boxplot([z[c] for c in feats])
    axes[0].set_xticks(range(1, len(feats) + 1), feats, rotation=20)
    axes[0].set_ylabel("z-оценка")
    axes[0].set_title("Ящики с усами (после z-нормировки)")
    axes[0].grid(axis="y", alpha=0.3)
    axes[1].bar(["0 — нет", "1 — диабет"], counts.values,
                color=[COLORS[0], COLORS[1]])
    for i, v in enumerate(counts.values):
        axes[1].text(i, v + 5, str(v), ha="center")
    axes[1].set_ylim(0, counts.max() * 1.12)
    axes[1].set_title("Баланс классов")
    save(fig, "03_boxplots_classes.png")

    fig, ax = plt.subplots(figsize=(10, 4))
    w = 0.12
    qs = df[feats].quantile([0.0, 0.25, 0.5, 0.75, 1.0])
    rel = (df[feats].describe().loc[["mean", "std"]])
    show = pd.concat([qs.rename(index={0.0: "min", 0.25: "25%", 0.5: "50%",
                                       0.75: "75%", 1.0: "max"}), rel])
    norm = show.div(df[feats].max(), axis=1)
    for i, (name, row) in enumerate(norm.iterrows()):
        ax.bar(np.arange(len(feats)) + (i - 3) * w, row.values, width=w,
               label=name)
    ax.set_xticks(range(len(feats)), feats, rotation=20)
    ax.set_ylabel("доля от максимума")
    ax.set_title("Статистики признаков, нормированные на максимум признака")
    ax.legend(ncol=7, fontsize=8)
    save(fig, "04_stats_bars.png")


def preprocess(df):
    log("## Предобработка\n")
    df = df.copy()
    df[ZERO_AS_NAN] = df[ZERO_AS_NAN].replace(0, np.nan)
    log(f"- Нули в {', '.join(f'`{c}`' for c in ZERO_AS_NAN)} → NaN: "
        f"{int(df.isna().sum().sum())} пропусков.")
    dups = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    log(f"- Дубликатов: {dups}.")
    cat = [c for c in df.columns if df[c].dtype == object]
    df = one_hot(df, cat)
    log(f"- Категориальных признаков: {len(cat)} (все признаки числовые).")

    feats = [c for c in df.columns if c != TARGET]
    x = df[feats].to_numpy(float)
    y = df[TARGET].to_numpy(int)
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.2, seed=SEED)
    tr = pd.DataFrame(x_tr, columns=feats)
    te = pd.DataFrame(x_te, columns=feats)
    imp = MedianImputer().fit(tr)
    tr, te = imp.transform(tr), imp.transform(te)
    log("- Пропуски заполнены медианами обучающей выборки: "
        + ", ".join(f"{c} = {imp.medians_[c]:g}" for c in ZERO_AS_NAN) + ".")
    scaler = StandardScaler().fit(tr.to_numpy())
    a = scaler.transform(tr.to_numpy())
    b = scaler.transform(te.to_numpy())
    log("- z-нормировка по статистикам обучающей выборки.")
    log(f"- Стратифицированное разбиение 80/20 (seed={SEED}): обучающая "
        f"{len(y_tr)} ({y_tr.mean():.1%} класса 1), тестовая {len(y_te)} "
        f"({y_te.mean():.1%} класса 1).\n")

    full = pd.concat([tr, te], ignore_index=True)
    full[TARGET] = np.concatenate([y_tr, y_te])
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
    return feats, a, b, y_tr, y_te, scaler


def cross_val(a, y_tr, method, lr, folds=5):
    order = np.random.default_rng(SEED).permutation(len(y_tr))
    parts = np.array_split(order, folds)
    acc = {it: [] for it in ITERS}
    f1 = {it: [] for it in ITERS}
    loss = {it: [] for it in ITERS}
    for i in range(folds):
        val = parts[i]
        trn = np.concatenate([parts[j] for j in range(folds) if j != i])
        m = LogisticRegression(lr=lr, n_iter=max(ITERS), method=method,
                               seed=SEED).fit(a[trn], y_tr[trn],
                                              snapshots=ITERS)
        for it in ITERS:
            with np.errstate(over="ignore", invalid="ignore"):
                p = sigmoid(m._design(a[val]) @ m.snapshots[it])
            r = classification_metrics(y_tr[val], (p >= 0.5).astype(int))
            acc[it].append(r["accuracy"])
            f1[it].append(r["f1"])
            loss[it].append(log_loss(y_tr[val], p))
    return tuple({it: float(np.mean(v)) for it, v in d.items()}
                 for d in (acc, f1, loss))


def grid(a, b, y_tr, y_te):
    rows, models = [], {}
    for method in METHODS:
        for lr in LRS:
            cv_acc, cv_f1, cv_loss = cross_val(a, y_tr, method, lr)
            m = LogisticRegression(lr=lr, n_iter=max(ITERS), method=method,
                                   seed=SEED).fit(a, y_tr, snapshots=ITERS)
            models[(method, lr)] = m
            for it in ITERS:
                w = m.snapshots[it]
                with np.errstate(over="ignore", invalid="ignore"):
                    p_tr = sigmoid(m._design(a) @ w)
                    p_te = sigmoid(m._design(b) @ w)
                r = classification_metrics(y_te, (p_te >= 0.5).astype(int))
                rows.append(dict(method=method, lr=lr, iters=it,
                                 cv_loss=cv_loss[it], cv_acc=cv_acc[it],
                                 cv_f1=cv_f1[it],
                                 train_loss=log_loss(y_tr, p_tr),
                                 test_loss=log_loss(y_te, p_te), **r))
    return pd.DataFrame(rows), models


def report_grid(res):
    log("## Все комбинации гиперпараметров (тестовая выборка, порог 0.5)\n")
    for method, title in METHODS.items():
        log(f"### {title}\n")
        t = res[res["method"] == method].copy()
        t.index = [f"lr={r.lr:g}, it={r.iters}" for r in t.itertuples()]
        t = t[["cv_loss", "cv_f1", "train_loss", "test_loss", "accuracy",
               "precision", "recall", "f1", "tp", "fp", "tn", "fn"]]
        log(md_table(t) + "\n")

    cols = ["lr", "iters", "cv_loss", "cv_acc", "cv_f1", "train_loss",
            "accuracy", "precision", "recall", "f1"]
    log("## Лучшие комбинации по log loss 5-кратной кросс-валидации (train)\n")
    best = res.loc[res.groupby("method")["cv_loss"].idxmin()].set_index("method")
    best = best.loc[list(METHODS)]
    best.index = [METHODS[m] for m in best.index]
    log(md_table(best[cols]) + "\n")
    log("## Для сравнения: лучшие комбинации по F1 на тесте\n")
    bt = res.loc[res.groupby("method")["f1"].idxmax()].set_index("method")
    bt = bt.loc[list(METHODS)]
    bt.index = [METHODS[m] for m in bt.index]
    log(md_table(bt[cols]) + "\n")
    log("## Для сравнения: лучшие комбинации по F1 кросс-валидации\n")
    bf = res.loc[res.groupby("method")["cv_f1"].idxmax()].set_index("method")
    bf = bf.loc[list(METHODS)]
    bf.index = [METHODS[m] for m in bf.index]
    log(md_table(bf[cols]) + "\n")

    log("## Минимальная достигнутая функция потерь (train)\n")
    mins = res.groupby("method")["train_loss"].min()
    for m, v in mins.items():
        log(f"- {METHODS[m]}: {v:.6f}")
    log("")

    conv = res[res["train_loss"] <= mins.min() + 1e-3]
    first = conv.sort_values("iters").groupby(["method", "lr"]).first()
    log("## Сходимость: первое число итераций, при котором train log loss "
        f"отличается от оптимума ({mins.min():.6f}) меньше чем на 0.001\n")
    t = first["iters"].unstack("lr")
    t = t.reindex(index=list(METHODS), columns=LRS)
    t.index = [METHODS[m] for m in t.index]
    t.columns = [f"lr={c:g}" for c in t.columns]
    t = t.map(lambda v: "—" if pd.isna(v) else str(int(v)))
    log(md_table(t) + "\n")
    log("«—» — не сошлось за 5000 итераций.\n")
    return best


def heatmaps(res):
    fig, axes = plt.subplots(2, 3, figsize=(17, 10),
                             gridspec_kw={"hspace": 0.35, "wspace": 0.25})
    for row, metric in enumerate(["accuracy", "f1"]):
        for col, (method, title) in enumerate(METHODS.items()):
            ax = axes[row, col]
            t = res[res["method"] == method].pivot(index="lr", columns="iters",
                                                   values=metric)
            im = ax.imshow(t.values, cmap="viridis", vmin=0.45, vmax=0.82,
                           aspect="auto")
            for i in range(t.shape[0]):
                for j in range(t.shape[1]):
                    v = t.values[i, j]
                    ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                            fontsize=8, color="white" if v < 0.7 else "black")
            ax.set_xticks(range(t.shape[1]), t.columns)
            ax.set_yticks(range(t.shape[0]), [f"{v:g}" for v in t.index])
            ax.set_xlabel("итераций (эпох для SGD)")
            ax.set_ylabel("learning rate")
            ax.set_title(f"{title}: {metric}")
    fig.colorbar(im, ax=axes, shrink=0.6)
    fig.suptitle("Метрики на тестовой выборке в зависимости от гиперпараметров")
    fig.savefig(FIG / "06_heatmaps.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def loss_curves(models, best_loss):
    fig, axes = plt.subplots(1, 3, figsize=(17, 4.8), sharey=True)
    cmap = plt.get_cmap("plasma")
    for ax, (method, title) in zip(axes, METHODS.items()):
        for i, lr in enumerate(LRS):
            h = np.array(models[(method, lr)].history)
            ax.plot(np.arange(1, len(h) + 1), h, color=cmap(i / len(LRS)),
                    label=f"lr = {lr:g}")
        ax.axhline(best_loss, color="black", ls=":", lw=1,
                   label=f"оптимум {best_loss:.4f}")
        ax.set_xscale("log")
        ax.set_ylim(best_loss - 0.02, 0.72)
        ax.set_xlabel("номер итерации + 1 (эпохи для SGD), лог. шкала")
        ax.set_title(title)
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("log loss на обучающей выборке")
    axes[0].legend(fontsize=8)
    fig.suptitle("Сходимость: функция потерь по итерациям")
    save(fig, "07_loss_curves.png")


def metric_lines(res):
    fig, axes = plt.subplots(1, 3, figsize=(17, 4.5), sharey=True)
    lr_fixed = 0.1
    for ax, (method, title) in zip(axes, METHODS.items()):
        t = res[(res["method"] == method) & (res["lr"] == lr_fixed)]
        for metric, c in zip(["accuracy", "precision", "recall", "f1"],
                             ["#4C72B0", "#55A868", "#C44E52", "#8172B2"]):
            ax.plot(t["iters"], t[metric], marker="o", color=c, label=metric)
        ax.set_xscale("log")
        ax.set_xlabel("итераций")
        ax.set_title(f"{title}, lr = {lr_fixed}")
        ax.grid(alpha=0.3)
    axes[0].legend()
    fig.suptitle("Метрики на тесте в зависимости от числа итераций")
    save(fig, "08_metrics_vs_iters.png")


def final_model(a, b, y_tr, y_te, feats, scaler):
    log("## Итоговая модель (метод Ньютона, lr = 1, 10 итераций)\n")
    m = LogisticRegression(lr=1.0, n_iter=10, method="newton").fit(a, y_tr)
    p = m.predict_proba(b)
    r = classification_metrics(y_te, m.predict(b))
    log(f"Train log loss = {m.history[-1]:.6f}, test log loss = "
        f"{log_loss(y_te, p):.6f}\n")
    log(f"Accuracy = {r['accuracy']:.4f}, Precision = {r['precision']:.4f}, "
        f"Recall = {r['recall']:.4f}, F1 = {r['f1']:.4f}; TP = {r['tp']}, "
        f"FP = {r['fp']}, TN = {r['tn']}, FN = {r['fn']}\n")
    raw = m.coef_ / scaler.std_
    coef = pd.DataFrame({"β (норм.)": m.coef_, "exp(β) на 1σ": np.exp(m.coef_),
                         "β (исх. ед.)": raw}, index=feats)
    coef = coef.reindex(coef["β (норм.)"].abs().sort_values(
        ascending=False).index)
    log(f"Свободный член (норм.): {m.intercept_:.4f}\n")
    log(md_table(coef) + "\n")

    log("Метрики итоговой модели при разных порогах:\n")
    th = {}
    for t in [0.3, 0.4, 0.5, 0.6]:
        q = classification_metrics(y_te, (p >= t).astype(int))
        th[f"порог {t}"] = {k: q[k] for k in ["accuracy", "precision",
                                              "recall", "f1"]}
    log(md_table(pd.DataFrame(th).T) + "\n")

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5),
                             gridspec_kw={"width_ratios": [1.4, 1]})
    order = np.argsort(coef["β (норм.)"].values)
    vals = coef["β (норм.)"].values[order]
    axes[0].barh(coef.index[order], vals,
                 color=["#C44E52" if v > 0 else "#4C72B0" for v in vals])
    axes[0].axvline(0, color="black", lw=0.8)
    axes[0].set_title("Коэффициенты (на 1σ признака)")
    cm = np.array([[r["tn"], r["fp"]], [r["fn"], r["tp"]]])
    axes[1].imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            axes[1].text(j, i, cm[i, j], ha="center", va="center", fontsize=14,
                         color="white" if cm[i, j] > cm.max() / 2 else "black")
    axes[1].set_xticks([0, 1], ["0", "1"])
    axes[1].set_yticks([0, 1], ["0", "1"])
    axes[1].set_xlabel("предсказано")
    axes[1].set_ylabel("факт")
    axes[1].set_title("Матрица ошибок итоговой модели (тест)")
    save(fig, "09_final_model.png")
    return m


def main():
    FIG.mkdir(exist_ok=True)
    df = load()
    statistics(df)
    feats, a, b, y_tr, y_te, scaler = preprocess(df)
    res, models = grid(a, b, y_tr, y_te)
    report_grid(res)
    heatmaps(res)
    loss_curves(models, res["train_loss"].min())
    metric_lines(res)
    final_model(a, b, y_tr, y_te, feats, scaler)
    RESULTS.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"\nСохранено: {RESULTS.name}, графики в {FIG.name}/")


if __name__ == "__main__":
    main()
