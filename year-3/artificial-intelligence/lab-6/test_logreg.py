import unittest

import numpy as np

from logreg import (LogisticRegression, classification_metrics, log_loss,
                    sigmoid, solve_gauss, train_test_split)


def make_data(n=400, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, 3))
    w = np.array([1.5, -2.0, 0.5])
    p = sigmoid(0.3 + x @ w)
    y = (rng.random(n) < p).astype(int)
    return x, y


class TestFunctions(unittest.TestCase):
    def test_sigmoid(self):
        self.assertAlmostEqual(sigmoid(np.array([0.0]))[0], 0.5)
        s = sigmoid(np.array([-1000.0, 1000.0, 2.0]))
        self.assertTrue(np.all(np.isfinite(s)))
        np.testing.assert_allclose(s, [0.0, 1.0, 1 / (1 + np.exp(-2))])
        z = np.linspace(-5, 5, 11)
        np.testing.assert_allclose(sigmoid(z) + sigmoid(-z), 1.0)

    def test_log_loss(self):
        self.assertAlmostEqual(log_loss([1, 0], [0.5, 0.5]), np.log(2))
        self.assertAlmostEqual(log_loss([1, 0], [0.8, 0.1]),
                               -(np.log(0.8) + np.log(0.9)) / 2)
        self.assertTrue(np.isfinite(log_loss([1], [0.0])))

    def test_gauss(self):
        rng = np.random.default_rng(1)
        a = rng.normal(size=(5, 5))
        b = rng.normal(size=5)
        np.testing.assert_allclose(solve_gauss(a, b), np.linalg.solve(a, b),
                                   atol=1e-10)

    def test_gradient_numeric(self):
        x, y = make_data(50)
        m = LogisticRegression()
        xd = m._design(x)
        w = np.array([0.1, -0.2, 0.3, 0.05])
        g = m.gradient(xd, y, sigmoid(xd @ w))
        num = np.zeros_like(w)
        for i in range(len(w)):
            e = np.zeros_like(w)
            e[i] = 1e-6
            num[i] = (log_loss(y, sigmoid(xd @ (w + e)))
                      - log_loss(y, sigmoid(xd @ (w - e)))) / 2e-6
        np.testing.assert_allclose(g, num, atol=1e-7)


class TestTraining(unittest.TestCase):
    def test_methods_reach_same_optimum(self):
        x, y = make_data()
        newton = LogisticRegression(lr=1, n_iter=20, method="newton").fit(x, y)
        gd = LogisticRegression(lr=1, n_iter=3000, method="gd").fit(x, y)
        sgd = LogisticRegression(lr=0.05, n_iter=300, method="sgd").fit(x, y)
        np.testing.assert_allclose(gd.w, newton.w, atol=1e-4)
        np.testing.assert_allclose(sgd.w, newton.w, atol=0.1)
        xd = newton._design(x)
        g = newton.gradient(xd, y, sigmoid(xd @ newton.w))
        self.assertLess(np.abs(g).max(), 1e-10)

    def test_recovers_true_weights(self):
        x, y = make_data(20000, seed=3)
        m = LogisticRegression(lr=1, n_iter=15, method="newton").fit(x, y)
        np.testing.assert_allclose(m.w, [0.3, 1.5, -2.0, 0.5], atol=0.1)

    def test_loss_decreases_for_gd(self):
        x, y = make_data()
        h = LogisticRegression(lr=0.1, n_iter=200, method="gd").fit(x, y).history
        self.assertTrue(np.all(np.diff(h) <= 1e-12))
        self.assertAlmostEqual(h[0], np.log(2))

    def test_snapshots(self):
        x, y = make_data()
        full = LogisticRegression(lr=0.1, n_iter=50).fit(x, y, snapshots=[10])
        short = LogisticRegression(lr=0.1, n_iter=10).fit(x, y)
        np.testing.assert_allclose(full.snapshots[10], short.w)

    def test_errors(self):
        with self.assertRaises(ValueError):
            LogisticRegression(method="adam")
        with self.assertRaises(RuntimeError):
            LogisticRegression().predict(np.zeros((1, 2)))


class TestHelpers(unittest.TestCase):
    def test_metrics(self):
        r = classification_metrics([1, 1, 0, 0, 1], [1, 0, 0, 1, 1])
        self.assertAlmostEqual(r["accuracy"], 0.6)
        self.assertAlmostEqual(r["precision"], 2 / 3)
        self.assertAlmostEqual(r["recall"], 2 / 3)
        self.assertAlmostEqual(r["f1"], 2 / 3)

    def test_split(self):
        x = np.arange(100).reshape(-1, 1)
        y = np.array([0] * 65 + [1] * 35)
        a, b, ya, yb = train_test_split(x, y, 0.2, seed=0)
        self.assertEqual((len(ya), len(yb)), (80, 20))
        self.assertEqual(int(yb.sum()), 7)


if __name__ == "__main__":
    unittest.main()
