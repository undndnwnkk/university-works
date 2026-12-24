import numpy as np
import pandas as pd


class KNNClassifier:
    def __init__(self, k=5):
        if k < 1:
            raise ValueError("k должно быть не меньше 1")
        self.k = k
        self.x_ = None
        self.y_ = None

    def fit(self, x, y):
        self.x_ = np.asarray(x, dtype=float)
        self.y_ = np.asarray(y).astype(int).reshape(-1)
        if self.x_.shape[0] != self.y_.shape[0]:
            raise ValueError("число строк X и длина y не совпадают")
        if self.k > self.x_.shape[0]:
            raise ValueError("k больше числа обучающих объектов")
        self.classes_ = np.unique(self.y_)
        return self

    def distances(self, x):
        x = np.asarray(x, dtype=float)
        sq = (np.sum(x ** 2, axis=1)[:, None]
              + np.sum(self.x_ ** 2, axis=1)[None, :]
              - 2 * x @ self.x_.T)
        return np.sqrt(np.maximum(sq, 0.0))

    def kneighbors(self, x):
        d = self.distances(x)
        idx = np.argsort(d, axis=1, kind="stable")[:, :self.k]
        return np.take_along_axis(d, idx, axis=1), idx

    def _vote(self, dist, labels):
        best, best_count, best_dist = None, -1, np.inf
        for c in self.classes_:
            mask = labels == c
            count = int(mask.sum())
            total = float(dist[mask].sum())
            if count > best_count or (count == best_count and total < best_dist):
                best, best_count, best_dist = c, count, total
        return best

    def predict(self, x):
        if self.x_ is None:
            raise RuntimeError("модель не обучена: сначала вызовите fit()")
        dist, idx = self.kneighbors(x)
        labels = self.y_[idx]
        return np.array([self._vote(d, l) for d, l in zip(dist, labels)])

    def predict_proba(self, x):
        _, idx = self.kneighbors(x)
        return (self.y_[idx] == 1).mean(axis=1)


def train_test_split(x, y, test_size=0.2, seed=42, stratify=True):
    y = np.asarray(y)
    rng = np.random.default_rng(seed)
    if stratify:
        test_idx, train_idx = [], []
        for c in np.unique(y):
            idx = rng.permutation(np.flatnonzero(y == c))
            n_test = int(round(len(idx) * test_size))
            test_idx.append(idx[:n_test])
            train_idx.append(idx[n_test:])
        test_idx = rng.permutation(np.concatenate(test_idx))
        train_idx = rng.permutation(np.concatenate(train_idx))
    else:
        idx = rng.permutation(len(y))
        n_test = int(round(len(y) * test_size))
        test_idx, train_idx = idx[:n_test], idx[n_test:]
    return x[train_idx], x[test_idx], y[train_idx], y[test_idx]


class StandardScaler:
    def fit(self, x):
        x = np.asarray(x, dtype=float)
        self.mean_ = x.mean(axis=0)
        self.std_ = x.std(axis=0)
        self.std_[self.std_ == 0] = 1.0
        return self

    def transform(self, x):
        return (np.asarray(x, dtype=float) - self.mean_) / self.std_

    def fit_transform(self, x):
        return self.fit(x).transform(x)


class MedianImputer:
    def fit(self, df):
        self.medians_ = df.median(numeric_only=True)
        return self

    def transform(self, df):
        return df.fillna(self.medians_)


def one_hot(df, columns):
    if not columns:
        return df.copy()
    return pd.get_dummies(df, columns=columns, drop_first=True, dtype=float)


def confusion_matrix(y_true, y_pred, labels=(0, 1)):
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    m = np.zeros((len(labels), len(labels)), dtype=int)
    for i, a in enumerate(labels):
        for j, b in enumerate(labels):
            m[i, j] = int(np.sum((y_true == a) & (y_pred == b)))
    return m


def classification_metrics(y_true, y_pred):
    (tn, fp), (fn, tp) = confusion_matrix(y_true, y_pred)
    accuracy = (tp + tn) / (tp + tn + fp + fn)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = (2 * precision * recall / (precision + recall)
          if precision + recall else 0.0)
    return dict(accuracy=accuracy, precision=precision, recall=recall, f1=f1,
                tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp))
