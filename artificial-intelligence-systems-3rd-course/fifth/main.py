from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from tree import (DecisionTree, accuracy, auc, average_precision, confusion,
                  gain_ratio, information_gain, pr_curve, precision, recall,
                  roc_curve, split_info, train_test_split)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "students.csv"
FIG = ROOT / "figures"
RESULTS = ROOT / "results.md"
SEED = 42
SUCCESS_GRADE = 3
N_EXPERIMENTS = 200

NAMES = {
    "1": "Age", "2": "Sex", "3": "HighSchool", "4": "Scholarship",
    "5": "Work", "6": "Activity", "7": "Partner", "8": "Salary",
    "9": "Transport", "10": "Accommodation", "11": "MotherEdu",
    "12": "FatherEdu", "13": "Siblings", "14": "ParentStatus",
    "15": "MotherJob", "16": "FatherJob", "17": "StudyHours",
    "18": "ReadNonSci", "19": "ReadSci", "20": "Seminars", "21": "Projects",
    "22": "Attendance", "23": "PrepWith", "24": "PrepWhen", "25": "Notes",
    "26": "Listening", "27": "Discussion", "28": "FlipClass",
    "29": "GPA", "30": "ExpectedGPA", "COURSE ID": "Course",
}
GRADES = {0: "Fail", 1: "DD", 2: "DC", 3: "CC", 4: "CB", 5: "BB", 6: "BA",
          7: "AA"}
VALUES = {
    "Age": {1: "18–21", 2: "22–25", 3: "26+"},
    "Sex": {1: "жен", 2: "муж"},
    "Scholarship": {1: "нет", 2: "25%", 3: "50%", 4: "75%", 5: "100%"},
    "Work": {1: "да", 2: "нет"},
    "Activity": {1: "да", 2: "нет"},
    "Partner": {1: "да", 2: "нет"},
    "StudyHours": {1: "0", 2: "<5", 3: "6–10", 4: "11–20", 5: ">20"},
    "Attendance": {1: "всегда", 2: "иногда", 3: "никогда"},
    "Notes": {1: "никогда", 2: "иногда", 3: "всегда"},
    "Listening": {1: "никогда", 2: "иногда", 3: "всегда"},
    "GPA": {1: "<2.00", 2: "2.00–2.49", 3: "2.50–2.99", 4: "3.00–3.49",
            5: "≥3.50"},
    "ExpectedGPA": {1: "<2.00", 2: "2.00–2.49", 3: "2.50–2.99",
                    4: "3.00–3.49", 5: "≥3.50"},
}

out = []


def value_name(feature, v):
    return VALUES.get(feature, {}).get(v, str(v))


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
    df = pd.read_csv(DATA, encoding="utf-8-sig")
    log("# Результаты лабораторной работы №5\n")
    log(f"Файл: `{DATA.relative_to(ROOT)}`, строк: {len(df)}, "
        f"столбцов: {df.shape[1]}\n")
    return df


def preprocess(df):
    log("## Предобработка\n")
    missing = int(df.isna().sum().sum())
    log(f"- Пропусков: {missing}.")
    dups = int(df.drop(columns="STUDENT ID").duplicated().sum())
    log(f"- Строк-дубликатов (без учёта STUDENT ID): {dups}.")
    df = df.drop(columns="STUDENT ID").rename(columns=NAMES)
    log("- Столбец `STUDENT ID` удалён (уникальный идентификатор, "
        "не несёт информации).")
    df["Success"] = (df["GRADE"] >= SUCCESS_GRADE).astype(int)
    log(f"- Целевая метрика: `Success` = 1, если GRADE ≥ {SUCCESS_GRADE} "
        f"({GRADES[SUCCESS_GRADE]} и выше), иначе 0.")
    counts = df["Success"].value_counts().sort_index()
    log(f"- Неуспешных: {counts[0]}, успешных: {counts[1]} "
        f"({counts[1] / len(df):.1%}).\n")
    return df


def statistics(df):
    log("## Статистика по датасету\n")
    feats = [c for c in df.columns if c not in ("GRADE", "Success")]
    stats = df[feats + ["GRADE"]].describe(
        percentiles=[0.25, 0.5, 0.75]).T
    stats["unique"] = df[feats + ["GRADE"]].nunique()
    log(md_table(stats, "{:.2f}") + "\n")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    g = df["GRADE"].value_counts().sort_index()
    colors = ["#C44E52" if k < SUCCESS_GRADE else "#55A868" for k in g.index]
    axes[0].bar([f"{k}\n{GRADES[k]}" for k in g.index], g.values, color=colors)
    for i, v in enumerate(g.values):
        axes[0].text(i, v + 0.5, str(v), ha="center")
    axes[0].axvline(SUCCESS_GRADE - 0.5, color="black", ls="--")
    axes[0].set_title("Распределение GRADE (красный — неуспешные)")
    axes[0].set_ylim(0, g.max() * 1.15)
    s = df["Success"].value_counts().sort_index()
    axes[1].bar(["0 — неуспешный", "1 — успешный"], s.values,
                color=["#C44E52", "#55A868"])
    for i, v in enumerate(s.values):
        axes[1].text(i, v + 1, str(v), ha="center")
    axes[1].set_ylim(0, s.max() * 1.15)
    axes[1].set_title("Целевая переменная Success")
    save(fig, "01_grade.png")

    fig, ax = plt.subplots(figsize=(9, 10))
    ax.axis("off")
    show = stats[["count", "mean", "std", "min", "25%", "50%", "75%", "max",
                  "unique"]].round(2)
    t = ax.table(cellText=show.values, rowLabels=show.index,
                 colLabels=show.columns, loc="center", cellLoc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    t.scale(1, 1.3)
    ax.set_title("Описательная статистика (все признаки закодированы целыми числами)")
    save(fig, "02_stats_table.png")

    fig, axes = plt.subplots(4, 8, figsize=(20, 10))
    for ax, col in zip(axes.flat, feats):
        ct = pd.crosstab(df[col], df["Success"])
        x = np.arange(len(ct))
        ax.bar(x - 0.2, ct[0], width=0.4, color="#C44E52")
        ax.bar(x + 0.2, ct[1], width=0.4, color="#55A868")
        ax.set_xticks(x, ct.index)
        ax.set_title(col, fontsize=10)
        ax.tick_params(labelsize=7)
    axes.flat[-1].axis("off")
    axes.flat[0].legend(["неуспешные", "успешные"], fontsize=7)
    fig.suptitle("Распределение значений признаков по классам")
    save(fig, "03_features.png")

    return feats


def evaluate(y_true, scores, threshold=0.5):
    pred = [int(s >= threshold) for s in scores]
    fpr, tpr, _ = roc_curve(y_true, scores)
    rec, prec, _ = pr_curve(y_true, scores)
    return dict(
        accuracy=accuracy(y_true, pred), precision=precision(y_true, pred),
        recall=recall(y_true, pred), roc_auc=auc(fpr, tpr),
        pr_auc=auc(rec, prec), ap=average_precision(rec, prec),
        cm=confusion(y_true, pred), fpr=fpr, tpr=tpr, rec=rec, prec=prec)


def pick_features(feats, seed):
    k = int(np.sqrt(len(feats)))
    rng = np.random.default_rng(seed)
    idx = sorted(rng.choice(len(feats), size=k, replace=False))
    return [feats[i] for i in idx]


def main_tree(df, feats):
    chosen = pick_features(feats, SEED)
    log("## Случайный отбор признаков\n")
    log(f"Признаков n = {len(feats)}, отбирается ⌊√n⌋ = "
        f"{int(np.sqrt(len(feats)))}: "
        + ", ".join(f"`{c}`" for c in chosen) + "\n")

    x = df[chosen].to_numpy(int)
    y = df["Success"].to_numpy(int)
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, test_size=0.3, seed=SEED)
    log(f"Стратифицированное разбиение 70/30 (seed={SEED}): обучающая "
        f"{len(y_tr)} ({y_tr.mean():.1%} успешных), тестовая {len(y_te)} "
        f"({y_te.mean():.1%} успешных).\n")

    log("Information gain и gain ratio каждого признака в корне "
        "(обучающая выборка):\n")
    root = pd.DataFrame({
        "IG": [information_gain(x_tr[:, i], y_tr) for i in range(len(chosen))],
        "SplitInfo": [split_info(x_tr[:, i]) for i in range(len(chosen))],
        "GainRatio": [gain_ratio(x_tr[:, i], y_tr) for i in range(len(chosen))],
        "значений": [str(len(np.unique(x_tr[:, i]))) for i in range(len(chosen))],
    }, index=chosen).sort_values("GainRatio", ascending=False)
    log(md_table(root) + "\n")

    results = {}
    for name, crit in [("gain ratio (C4.5)", "gain_ratio"),
                       ("information gain (ID3)", "information_gain")]:
        tree = DecisionTree(criterion=crit).fit(x_tr, y_tr, chosen)
        r = evaluate(y_te, tree.predict_proba(x_te))
        r_tr = evaluate(y_tr, tree.predict_proba(x_tr))
        r["tree"] = tree
        r["train_acc"] = r_tr["accuracy"]
        results[name] = r
        log(f"## Дерево: критерий {name}\n")
        log(f"Глубина: {tree.depth()}, листьев: {tree.n_leaves()}, "
            f"accuracy на обучающей: {r_tr['accuracy']:.4f}\n")
        log("Структура (в скобках [неуспешные/успешные] обучающей выборки):\n")
        log("```")
        log(f"{chosen[tree.root.feature]}?  корень [{tree.root.counts[0]}/"
            f"{tree.root.counts[1]}]")
        for line in tree.to_text(value_names=value_name):
            log(line)
        log("```\n")
        tp, fp, tn, fn = r["cm"]
        log(f"Матрица ошибок (порог 0.5): TP = {tp}, FP = {fp}, TN = {tn}, "
            f"FN = {fn}\n")
        log(f"Accuracy = {r['accuracy']:.4f}, Precision = {r['precision']:.4f}, "
            f"Recall = {r['recall']:.4f}, AUC-ROC = {r['roc_auc']:.4f}, "
            f"AUC-PR = {r['pr_auc']:.4f}, AP = {r['ap']:.4f}\n")

    main = results["gain ratio (C4.5)"]
    fpr, tpr, thr = roc_curve(y_te, main["tree"].predict_proba(x_te))
    rec, prec, thr_pr = pr_curve(y_te, main["tree"].predict_proba(x_te))
    log("Точки ROC-кривой основного дерева:\n")
    pts = pd.DataFrame({"порог": [f"{t:.3f}" if t != float("inf") else "∞"
                                  for t in thr],
                        "FPR": fpr, "TPR": tpr,
                        "Recall": rec, "Precision": prec})
    log(md_table(pts.set_index("порог")) + "\n")

    plot_curves(main, y_te)
    plot_cm(main["cm"])
    plot_tree(main["tree"], chosen)
    return chosen, x_tr, x_te, y_tr, y_te, results


def plot_curves(r, y_te):
    tp, fp, tn, fn = r["cm"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].plot(r["fpr"], r["tpr"], marker="o", color="#4C72B0",
                 label=f"дерево: AUC-ROC = {r['roc_auc']:.3f}")
    axes[0].fill_between(r["fpr"], r["tpr"], alpha=0.12, color="#4C72B0")
    axes[0].plot([0, 1], [0, 1], ls="--", color="gray", label="случайный: 0.5")
    axes[0].scatter([fp / (fp + tn)], [tp / (tp + fn)], s=120, color="#C44E52",
                    zorder=3, label="порог 0.5")
    axes[1].plot(r["rec"], r["prec"], marker="o", color="#4C72B0",
                 label=f"дерево: AUC-PR = {r['pr_auc']:.3f}")
    axes[1].fill_between(r["rec"], r["prec"], alpha=0.12, color="#4C72B0")
    base = float(np.mean(y_te))
    axes[1].axhline(base, ls="--", color="gray",
                    label=f"случайный: {base:.3f}")
    axes[1].scatter([tp / (tp + fn)], [tp / (tp + fp)], s=120, color="#C44E52",
                    zorder=3, label="порог 0.5")
    axes[0].set_xlabel("FPR = FP / (FP + TN)")
    axes[0].set_ylabel("TPR = TP / (TP + FN)")
    axes[0].set_title("ROC-кривая")
    axes[1].set_xlabel("Recall = TP / (TP + FN)")
    axes[1].set_ylabel("Precision = TP / (TP + FP)")
    axes[1].set_title("PR-кривая")
    for ax in axes:
        ax.set_xlim(-0.02, 1.02)
        ax.set_ylim(-0.02, 1.05)
        ax.grid(alpha=0.3)
        ax.legend(loc="lower right" if ax is axes[0] else "lower left")
    save(fig, "04_roc_pr.png")


def plot_cm(cm):
    tp, fp, tn, fn = cm
    m = np.array([[tn, fp], [fn, tp]])
    fig, ax = plt.subplots(figsize=(4.2, 3.8))
    ax.imshow(m, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{['TN', 'FP', 'FN', 'TP'][2 * i + j]}\n{m[i, j]}",
                    ha="center", va="center", fontsize=13,
                    color="white" if m[i, j] > m.max() / 2 else "black")
    ax.set_xticks([0, 1], ["0", "1"])
    ax.set_yticks([0, 1], ["0", "1"])
    ax.set_xlabel("предсказано")
    ax.set_ylabel("факт")
    ax.set_title("Матрица ошибок (тест)")
    save(fig, "05_confusion.png")


def plot_tree(tree, names):
    pos, edges, leaves = {}, [], [0]

    def walk(node, parent=None, edge=None):
        if node.is_leaf:
            x = leaves[0]
            leaves[0] += 1
        else:
            xs = [walk(c, node, value_name(names[node.feature], v))
                  for v, c in node.children.items()]
            x = (xs[0] + xs[-1]) / 2
        pos[id(node)] = (x, -node.depth, node)
        if parent is not None:
            edges.append((id(parent), id(node), edge))
        return x

    walk(tree.root)
    width = max(10, leaves[0] * 0.95)
    fig, ax = plt.subplots(figsize=(width, 2.0 * (tree.depth() + 1)))
    for a, b, label in edges:
        xa, ya, _ = pos[a]
        xb, yb, _ = pos[b]
        ax.plot([xa, xb], [ya, yb], color="gray", lw=0.8, zorder=1)
        ax.text((xa + xb) / 2, (ya + yb) / 2, label, fontsize=6.5,
                ha="center", va="center", color="#333",
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"))
    for x, y, node in pos.values():
        if node.is_leaf:
            color = "#55A868" if node.label else "#C44E52"
            text = f"{node.counts[0]}/{node.counts[1]}"
        else:
            color = "#4C72B0"
            text = f"{names[node.feature]}\n{node.counts[0]}/{node.counts[1]}"
        ax.text(x, y, text, ha="center", va="center", fontsize=7,
                color="white", zorder=2,
                bbox=dict(boxstyle="round,pad=0.3", fc=color, ec="none"))
    ax.set_xlim(-1, leaves[0])
    ax.set_ylim(-tree.depth() - 0.5, 0.5)
    ax.axis("off")
    ax.set_title("Дерево решений (gain ratio). Синий — узел-вопрос, зелёный — "
                 "лист «успешный», красный — «неуспешный»; числа — "
                 "неуспешные/успешные в обучающей выборке")
    save(fig, "06_tree.png")


def experiments(df, feats):
    log("## Повторение со случайными наборами признаков\n")
    y = df["Success"].to_numpy(int)
    rows = []
    for seed in range(N_EXPERIMENTS):
        chosen = pick_features(feats, seed)
        x = df[chosen].to_numpy(int)
        x_tr, x_te, y_tr, y_te = train_test_split(x, y, 0.3, seed=SEED)
        tree = DecisionTree().fit(x_tr, y_tr, chosen)
        r = evaluate(y_te, tree.predict_proba(x_te))
        rows.append(dict(seed=seed, feats=chosen, accuracy=r["accuracy"],
                         precision=r["precision"], recall=r["recall"],
                         roc_auc=r["roc_auc"], pr_auc=r["pr_auc"],
                         course="Course" in chosen))
    res = pd.DataFrame(rows)
    desc = res[["accuracy", "precision", "recall", "roc_auc", "pr_auc"]] \
        .describe(percentiles=[0.25, 0.5, 0.75]).T
    log(f"{N_EXPERIMENTS} случайных наборов по 5 признаков, то же разбиение:\n")
    log(md_table(desc[["mean", "std", "min", "25%", "50%", "75%", "max"]]) + "\n")
    g = res.groupby("course")[["accuracy", "roc_auc"]].mean()
    log(f"Средняя accuracy / AUC-ROC, если в наборе есть `Course` "
        f"(n = {int(res['course'].sum())}): {g.loc[True, 'accuracy']:.4f} / "
        f"{g.loc[True, 'roc_auc']:.4f}; если нет (n = "
        f"{int((~res['course']).sum())}): {g.loc[False, 'accuracy']:.4f} / "
        f"{g.loc[False, 'roc_auc']:.4f}\n")
    top = res.sort_values("roc_auc", ascending=False).head(5)
    top = top.assign(признаки=top["feats"].map(", ".join)).set_index(
        "признаки")[["accuracy", "precision", "recall", "roc_auc"]]
    log("Пять лучших наборов по AUC-ROC:\n")
    log(md_table(top) + "\n")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    for ax, metric in zip(axes, ["accuracy", "roc_auc"]):
        bins = np.linspace(res[metric].min(), res[metric].max(), 20)
        ax.hist(res.loc[res["course"], metric], bins=bins, alpha=0.7,
                color="#55A868", label="есть Course")
        ax.hist(res.loc[~res["course"], metric], bins=bins, alpha=0.7,
                color="#8172B2", label="нет Course")
        ax.axvline(res.loc[res["seed"] == SEED, metric].iloc[0], color="black",
                   lw=2, ls="--", label=f"основной набор (seed {SEED})")
        ax.set_title(f"{metric} на тесте")
        ax.set_ylabel("число наборов")
    axes[0].legend(fontsize=8)
    fig.suptitle(f"{N_EXPERIMENTS} деревьев на случайных наборах из 5 признаков")
    save(fig, "07_random_subsets.png")
    return res


def reference_all(df, feats):
    log("## Справочно: дерево на всех 31 признаке\n")
    x = df[feats].to_numpy(int)
    y = df["Success"].to_numpy(int)
    x_tr, x_te, y_tr, y_te = train_test_split(x, y, 0.3, seed=SEED)
    tree = DecisionTree().fit(x_tr, y_tr, feats)
    r = evaluate(y_te, tree.predict_proba(x_te))
    log(f"Корень: `{feats[tree.root.feature]}`, глубина {tree.depth()}, "
        f"листьев {tree.n_leaves()}. Accuracy = {r['accuracy']:.4f}, "
        f"Precision = {r['precision']:.4f}, Recall = {r['recall']:.4f}, "
        f"AUC-ROC = {r['roc_auc']:.4f}, AUC-PR = {r['pr_auc']:.4f}\n")


def depth_study(x_tr, x_te, y_tr, y_te, chosen):
    log("## Влияние ограничения глубины (основной набор признаков)\n")
    rows = {}
    for d in [1, 2, 3, 4, None]:
        tree = DecisionTree(max_depth=d).fit(x_tr, y_tr, chosen)
        r = evaluate(y_te, tree.predict_proba(x_te))
        tr = evaluate(y_tr, tree.predict_proba(x_tr))
        rows["без огр." if d is None else str(d)] = dict(
            листьев=str(tree.n_leaves()), train_acc=tr["accuracy"],
            accuracy=r["accuracy"], precision=r["precision"],
            recall=r["recall"], roc_auc=r["roc_auc"], pr_auc=r["pr_auc"])
    t = pd.DataFrame(rows).T
    t.index.name = None
    log(md_table(t) + "\n")


def main():
    FIG.mkdir(exist_ok=True)
    df = load()
    df = preprocess(df)
    feats = statistics(df)
    chosen, x_tr, x_te, y_tr, y_te, _ = main_tree(df, feats)
    depth_study(x_tr, x_te, y_tr, y_te, chosen)
    experiments(df, feats)
    reference_all(df, feats)
    RESULTS.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"\nСохранено: {RESULTS.name}, графики в {FIG.name}/")


if __name__ == "__main__":
    main()
