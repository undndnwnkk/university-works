import numpy as np
import pandas as pd

EPS = 1e-12


def sigmoid(z):
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1.0 + ez)
    return out


def log_loss(y, p):
    y = np.asarray(y, dtype=float)
    p = np.clip(np.asarray(p, dtype=float), EPS, 1 - EPS)
    return float(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def solve_gauss(a, b):
    a = np.array(a, dtype=float)
    b = np.array(b, dtype=float).reshape(-1)
    n = a.shape[0]
    m = np.hstack([a, b.reshape(-1, 1)])
    eps = 1e-12 * (np.abs(a).max() or 1.0)
    for col in range(n):
        pivot = col + int(np.argmax(np.abs(m[col:, col])))
        if abs(m[pivot, col]) < eps:
            raise np.linalg.LinAlgError("матрица вырождена")
        if pivot != col:
            m[[col, pivot]] = m[[pivot, col]]
        for row in range(col + 1, n):
            m[row, col:] -= m[row, col] / m[col, col] * m[col, col:]
    x = np.zeros(n)
    for row in range(n - 1, -1, -1):
        x[row] = (m[row, -1] - m[row, row + 1:n] @ x[row + 1:]) / m[row, row]
    return x


class LogisticRegression:
    METHODS = ("gd", "sgd", "newton")

    def __init__(self, lr=0.1, n_iter=1000, method="gd", batch_size=32,
                 seed=42):
        if method not in self.METHODS:
            raise ValueError(f"method: один из {self.METHODS}")
        self.lr = lr
        self.n_iter = n_iter
        self.method = method
        self.batch_size = batch_size
        self.seed = seed
        self.w = None
        self.history = []

    @staticmethod
    def _design(x):
        x = np.asarray(x, dtype=float)
        return np.hstack([np.ones((x.shape[0], 1)), x])

    def hypothesis(self, xd, w=None):
        return sigmoid(xd @ (self.w if w is None else w))

    @staticmethod
    def gradient(xd, y, p):
        return xd.T @ (p - y) / len(y)

    @staticmethod
    def hessian(xd, p):
        return (xd * (p * (1 - p))[:, None]).T @ xd / len(p)

    def fit(self, x, y, snapshots=()):
        xd = self._design(x)
        y = np.asarray(y, dtype=float).reshape(-1)
        if xd.shape[0] != y.shape[0]:
            raise ValueError("число строк X и длина y не совпадают")
        self.w = np.zeros(xd.shape[1])
        self.history = [log_loss(y, self.hypothesis(xd))]
        self.snapshots = {}
        marks = set(snapshots)
        rng = np.random.default_rng(self.seed)
        for it in range(1, self.n_iter + 1):
            if self.method == "gd":
                p = self.hypothesis(xd)
                self.w -= self.lr * self.gradient(xd, y, p)
            elif self.method == "sgd":
                order = rng.permutation(len(y))
                for start in range(0, len(y), self.batch_size):
                    b = order[start:start + self.batch_size]
                    p = self.hypothesis(xd[b])
                    self.w -= self.lr * self.gradient(xd[b], y[b], p)
            else:
                p = self.hypothesis(xd)
                h = self.hessian(xd, p) + 1e-8 * np.eye(len(self.w))
                self.w -= self.lr * solve_gauss(h, self.gradient(xd, y, p))
            loss = log_loss(y, self.hypothesis(xd))
            self.history.append(loss)
            if it in marks:
                self.snapshots[it] = self.w.copy()
        return self

    @property
    def intercept_(self):
        return self.w[0]

    @property
    def coef_(self):
        return self.w[1:]

    def predict_proba(self, x):
        if self.w is None:
            raise RuntimeError("модель не обучена: сначала вызовите fit()")
        return self.hypothesis(self._design(x))

    def predict(self, x, threshold=0.5):
        return (self.predict_proba(x) >= threshold).astype(int)


def train_test_split(x, y, test_size=0.2, seed=42):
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


class StandardScaler:
    def fit(self, x):
        x = np.asarray(x, dtype=float)
        self.mean_ = x.mean(axis=0)
        self.std_ = x.std(axis=0)
        self.std_[self.std_ == 0] = 1.0
        return self

    def transform(self, x):
        return (np.asarray(x, dtype=float) - self.mean_) / self.std_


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


def classification_metrics(y_true, y_pred):
    y_true = np.asarray(y_true).astype(int)
    y_pred = np.asarray(y_pred).astype(int)
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    accuracy = (tp + tn) / len(y_true)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = (2 * precision * recall / (precision + recall)
          if precision + recall else 0.0)
    return dict(accuracy=accuracy, precision=precision, recall=recall, f1=f1,
                tp=tp, fp=fp, tn=tn, fn=fn)
