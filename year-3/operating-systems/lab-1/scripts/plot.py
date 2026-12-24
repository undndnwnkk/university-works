import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.makedirs("report/figures", exist_ok=True)

WARMUP = 1
E = {"lseek": 0.05, "mmap": 0.01}
COLORS = {"seq": "tab:blue", "rand": "tab:orange"}
TITLES = {"lseek": "graph_traverse (read/lseek)", "mmap": "graph_traverse_mmap (mmap)"}


def describe(x, prog):
    n = len(x)
    mean = x.mean()
    s = x.std(ddof=1)
    t = stats.t.ppf(0.975, n - 1)
    half = t * s / np.sqrt(n)
    need = int(np.ceil((1.96 * s / (E[prog] * mean)) ** 2))
    return dict(n=n, mean=mean, std=s, ci_low=mean - half, ci_high=mean + half,
                ci_pct=100 * half / mean, n_needed=need)


def table(name):
    df = pd.read_csv(f"results/{name}.csv")
    df = df[df.run > WARMUP]
    rows = []
    for g in ["seq", "rand"]:
        d = df[df.graph == g]
        r = describe(d.wall_s, name.replace("pilot_", ""))
        r.update(series=name, graph=g, user=d.user_s.mean(), sys=d.sys_s.mean(),
                 vol_ctx=d.vol_ctx.mean(), minflt=d.minflt.mean())
        rows.append(r)
    return df, rows


rows = []
data = {}
for name in ["pilot_lseek", "pilot_mmap", "lseek", "mmap"]:
    df, r = table(name)
    data[name] = df
    rows += r

summary = pd.DataFrame(rows).set_index(["series", "graph"]).round(3)
summary.to_csv("results/summary.csv")
print(summary.to_string())

fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for ax, prog in zip(axes, ["lseek", "mmap"]):
    for i, g in enumerate(["seq", "rand"]):
        r = summary.loc[(prog, g)]
        ax.errorbar(i, r["mean"], yerr=r["ci_high"] - r["mean"], fmt="o", capsize=10,
                    color=COLORS[g], markersize=7)
    ax.set_xticks([0, 1], ["seq", "rand"])
    ax.set_xlim(-0.5, 1.5)
    ax.set_title(TITLES[prog])
    ax.set_ylabel("время, с")
    ax.grid(alpha=0.3)
fig.suptitle("Среднее время обхода и 95% доверительный интервал")
fig.tight_layout()
fig.savefig("report/figures/ci.png", dpi=150)

for prog in ["lseek", "mmap"]:
    df = data[prog]
    fig, ax = plt.subplots(figsize=(7, 4))
    for g in ["seq", "rand"]:
        x = df[df.graph == g].wall_s.to_numpy()
        ax.hist(x, bins=12, density=True, alpha=0.35, color=COLORS[g], label=f"{g}: гистограмма")
        grid = np.linspace(x.min() - 3 * x.std(), x.max() + 3 * x.std(), 300)
        ax.plot(grid, stats.gaussian_kde(x)(grid), color=COLORS[g], label=f"{g}: KDE")
    ax.set_title(f"Распределение времени: {TITLES[prog]}")
    ax.set_xlabel("время, с")
    ax.set_ylabel("плотность")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(f"report/figures/dist_{prog}.png", dpi=150)
