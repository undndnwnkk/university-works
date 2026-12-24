import numpy as np


def entropy(y):
    y = np.asarray(y)
    if len(y) == 0:
        return 0.0
    p = np.bincount(y, minlength=2) / len(y)
    p = p[p > 0]
    return float(-np.sum(p * np.log2(p)))


def split_groups(column):
    values, inverse = np.unique(column, return_inverse=True)
    return values, [np.flatnonzero(inverse == i) for i in range(len(values))]


def conditional_entropy(column, y):
    _, groups = split_groups(column)
    n = len(y)
    return sum(len(g) / n * entropy(y[g]) for g in groups)


def information_gain(column, y):
    return entropy(y) - conditional_entropy(column, y)


def split_info(column):
    _, groups = split_groups(column)
    n = len(column)
    w = np.array([len(g) / n for g in groups])
    return float(-np.sum(w * np.log2(w)))


def gain_ratio(column, y):
    si = split_info(column)
    if si == 0:
        return 0.0
    return information_gain(column, y) / si


class Node:
    def __init__(self, counts, depth):
        self.counts = counts
        self.depth = depth
        self.feature = None
        self.score = None
        self.children = {}

    @property
    def n(self):
        return int(self.counts.sum())

    @property
    def proba(self):
        return (self.counts[1] + 1) / (self.n + 2)

    @property
    def is_leaf(self):
        return not self.children

    @property
    def label(self):
        return int(self.counts[1] >= self.counts[0])


class DecisionTree:
    def __init__(self, criterion="gain_ratio", max_depth=None,
                 min_samples_split=2, min_gain=1e-9):
        if criterion not in ("gain_ratio", "information_gain"):
            raise ValueError("criterion: gain_ratio или information_gain")
        self.criterion = criterion
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_gain = min_gain
        self.root = None

    def _score(self, column, y):
        if self.criterion == "gain_ratio":
            return gain_ratio(column, y)
        return information_gain(column, y)

    def fit(self, x, y, feature_names=None):
        x = np.asarray(x)
        y = np.asarray(y).astype(int)
        if x.shape[0] != y.shape[0]:
            raise ValueError("число строк X и длина y не совпадают")
        self.n_features_ = x.shape[1]
        self.feature_names_ = (list(feature_names) if feature_names is not None
                               else [f"x{i}" for i in range(x.shape[1])])
        self.root = self._build(x, y, list(range(x.shape[1])), 0)
        return self

    def _build(self, x, y, features, depth):
        node = Node(np.bincount(y, minlength=2), depth)
        if (node.counts.min() == 0 or not features
                or len(y) < self.min_samples_split
                or (self.max_depth is not None and depth >= self.max_depth)):
            return node
        scores = {f: self._score(x[:, f], y) for f in features
                  if len(np.unique(x[:, f])) > 1}
        if not scores:
            return node
        best = max(scores, key=lambda f: (scores[f], -f))
        if information_gain(x[:, best], y) < self.min_gain:
            return node
        node.feature = best
        node.score = scores[best]
        rest = [f for f in features if f != best]
        values, groups = split_groups(x[:, best])
        for v, g in zip(values, groups):
            node.children[v.item()] = self._build(x[g], y[g], rest, depth + 1)
        return node

    def _leaf(self, row):
        node = self.root
        while not node.is_leaf:
            child = node.children.get(row[node.feature].item())
            if child is None:
                break
            node = child
        return node

    def predict_proba(self, x):
        if self.root is None:
            raise RuntimeError("дерево не обучено: сначала вызовите fit()")
        return np.array([self._leaf(row).proba for row in np.asarray(x)])

    def predict(self, x, threshold=0.5):
        return (self.predict_proba(x) >= threshold).astype(int)

    def depth(self, node=None):
        node = node or self.root
        if node.is_leaf:
            return 0
        return 1 + max(self.depth(c) for c in node.children.values())

    def n_leaves(self, node=None):
        node = node or self.root
        if node.is_leaf:
            return 1
        return sum(self.n_leaves(c) for c in node.children.values())

    def to_text(self, node=None, indent="", value_names=None):
        node = node or self.root
        lines = []
        if node.is_leaf:
            return lines
        name = self.feature_names_[node.feature]
        for v, child in node.children.items():
            label = value_names(name, v) if value_names else v
            head = f"{indent}{name} = {label}"
            if child.is_leaf:
                lines.append(f"{head} → класс {child.label} "
                             f"[{child.counts[0]}/{child.counts[1]}]")
            else:
                lines.append(f"{head} [{child.counts[0]}/{child.counts[1]}]")
                lines.extend(self.to_text(child, indent + "│   ", value_names))
        return lines


def train_test_split(x, y, test_size=0.3, seed=42):
    y = np.asarray(y)
    rng = np.random.default_rng(seed)
    test_idx, train_idx = [], []
    for c in np.unique(y):
        idx = rng.permutation(np.flatnonzero(y == c))
        n_test = int(round(len(idx) * test_size))
        test_idx.append(idx[:n_test])
        train_idx.append(idx[n_test:])
    test_idx = rng.permutation(np.concatenate(test_idx))
    train_idx = rng.permutation(np.concatenate(train_idx))
    return x[train_idx], x[test_idx], y[train_idx], y[test_idx]


def confusion(y_true, y_pred):
    tp = fp = tn = fn = 0
    for t, p in zip(y_true, y_pred):
        if t == 1 and p == 1:
            tp += 1
        elif t == 0 and p == 1:
            fp += 1
        elif t == 0 and p == 0:
            tn += 1
        else:
            fn += 1
    return tp, fp, tn, fn


def accuracy(y_true, y_pred):
    tp, fp, tn, fn = confusion(y_true, y_pred)
    return (tp + tn) / (tp + fp + tn + fn)


def precision(y_true, y_pred):
    tp, fp, _, _ = confusion(y_true, y_pred)
    return tp / (tp + fp) if tp + fp else 0.0


def recall(y_true, y_pred):
    tp, _, _, fn = confusion(y_true, y_pred)
    return tp / (tp + fn) if tp + fn else 0.0


def thresholds_curve(y_true, scores):
    y_true = [int(v) for v in y_true]
    scores = [float(s) for s in scores]
    pos = sum(y_true)
    neg = len(y_true) - pos
    pairs = sorted(zip(scores, y_true), key=lambda p: -p[0])
    points = [(float("inf"), 0, 0)]
    tp = fp = 0
    i = 0
    while i < len(pairs):
        t = pairs[i][0]
        while i < len(pairs) and pairs[i][0] == t:
            if pairs[i][1] == 1:
                tp += 1
            else:
                fp += 1
            i += 1
        points.append((t, tp, fp))
    return points, pos, neg


def roc_curve(y_true, scores):
    points, pos, neg = thresholds_curve(y_true, scores)
    fpr = [fp / neg for _, _, fp in points]
    tpr = [tp / pos for _, tp, _ in points]
    thr = [t for t, _, _ in points]
    return fpr, tpr, thr


def pr_curve(y_true, scores):
    points, pos, _ = thresholds_curve(y_true, scores)
    rec, prec, thr = [0.0], [1.0], [float("inf")]
    for t, tp, fp in points[1:]:
        rec.append(tp / pos)
        prec.append(tp / (tp + fp))
        thr.append(t)
    return rec, prec, thr


def auc(x, y):
    area = 0.0
    for i in range(1, len(x)):
        area += (x[i] - x[i - 1]) * (y[i] + y[i - 1]) / 2
    return area


def average_precision(rec, prec):
    return sum((rec[i] - rec[i - 1]) * prec[i] for i in range(1, len(rec)))
