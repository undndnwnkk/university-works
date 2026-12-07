import unittest

import numpy as np

from tree import (DecisionTree, Node, accuracy, auc, average_precision,
                  entropy, gain_ratio, information_gain, pr_curve, precision,
                  recall, roc_curve, split_info, train_test_split)

TENNIS = np.array([
    [0, 0, 0, 0, 0], [0, 0, 0, 1, 0], [1, 0, 0, 0, 1], [2, 1, 0, 0, 1],
    [2, 2, 1, 0, 1], [2, 2, 1, 1, 0], [1, 2, 1, 1, 1], [0, 1, 0, 0, 0],
    [0, 2, 1, 0, 1], [2, 1, 1, 0, 1], [0, 1, 1, 1, 1], [1, 1, 0, 1, 1],
    [1, 0, 1, 0, 1], [2, 1, 0, 1, 0],
])
X, Y = TENNIS[:, :4], TENNIS[:, 4]
NAMES = ["Outlook", "Temperature", "Humidity", "Wind"]


class TestCriteria(unittest.TestCase):
    def test_entropy(self):
        self.assertAlmostEqual(entropy(Y), 0.940, places=3)
        self.assertEqual(entropy(np.array([1, 1, 1])), 0.0)
        self.assertAlmostEqual(entropy(np.array([0, 1])), 1.0)

    def test_information_gain_quinlan(self):
        expected = [0.246, 0.029, 0.151, 0.048]
        for i, e in enumerate(expected):
            self.assertAlmostEqual(information_gain(X[:, i], Y), e, delta=1e-3)

    def test_gain_ratio(self):
        self.assertAlmostEqual(split_info(X[:, 0]), 1.577, places=3)
        self.assertAlmostEqual(gain_ratio(X[:, 0], Y), 0.156, places=3)
        self.assertEqual(gain_ratio(np.zeros(5, int), np.array([0, 1, 0, 1, 1])), 0.0)


class TestTree(unittest.TestCase):
    def test_quinlan_tree(self):
        for crit in ("information_gain", "gain_ratio"):
            t = DecisionTree(criterion=crit).fit(X, Y, NAMES)
            self.assertEqual(NAMES[t.root.feature], "Outlook")
            self.assertTrue(t.root.children[1].is_leaf)
            self.assertEqual(NAMES[t.root.children[0].feature], "Humidity")
            self.assertEqual(NAMES[t.root.children[2].feature], "Wind")
            self.assertEqual(accuracy(Y, t.predict(X)), 1.0)
            self.assertEqual(t.depth(), 2)
            self.assertEqual(t.n_leaves(), 5)

    def test_not_binary_and_no_lists(self):
        t = DecisionTree().fit(X, Y, NAMES)
        self.assertIsInstance(t.root, Node)
        self.assertIsInstance(t.root.children, dict)
        self.assertEqual(len(t.root.children), 3)

    def test_max_depth(self):
        t = DecisionTree(max_depth=1).fit(X, Y)
        self.assertEqual(t.depth(), 1)

    def test_unseen_value_uses_parent(self):
        t = DecisionTree().fit(X, Y)
        p = t.predict_proba(np.array([[7, 0, 0, 0]]))[0]
        self.assertAlmostEqual(p, (9 + 1) / (14 + 2))

    def test_predict_before_fit(self):
        with self.assertRaises(RuntimeError):
            DecisionTree().predict(X)


class TestMetrics(unittest.TestCase):
    def test_basic(self):
        y = [1, 1, 1, 0, 0]
        p = [1, 0, 1, 1, 0]
        self.assertAlmostEqual(accuracy(y, p), 0.6)
        self.assertAlmostEqual(precision(y, p), 2 / 3)
        self.assertAlmostEqual(recall(y, p), 2 / 3)

    def test_roc_perfect_and_inverse(self):
        y = [0, 0, 1, 1]
        fpr, tpr, _ = roc_curve(y, [0.1, 0.2, 0.8, 0.9])
        self.assertAlmostEqual(auc(fpr, tpr), 1.0)
        fpr, tpr, _ = roc_curve(y, [0.9, 0.8, 0.2, 0.1])
        self.assertAlmostEqual(auc(fpr, tpr), 0.0)

    def test_roc_auc_is_rank_probability(self):
        rng = np.random.default_rng(0)
        y = rng.integers(0, 2, 60)
        s = rng.integers(0, 8, 60) / 7
        fpr, tpr, _ = roc_curve(y, s)
        pos, neg = s[y == 1], s[y == 0]
        ref = np.mean([(a > b) + 0.5 * (a == b) for a in pos for b in neg])
        self.assertAlmostEqual(auc(fpr, tpr), ref)

    def test_pr_curve(self):
        y = [1, 0, 1, 0]
        rec, prec, _ = pr_curve(y, [0.9, 0.8, 0.7, 0.1])
        self.assertEqual(rec, [0.0, 0.5, 0.5, 1.0, 1.0])
        np.testing.assert_allclose(prec, [1, 1, 0.5, 2 / 3, 0.5])
        self.assertAlmostEqual(average_precision(rec, prec), 0.5 + 0.5 * 2 / 3)

    def test_split(self):
        x = np.arange(100).reshape(-1, 1)
        y = np.array([0] * 40 + [1] * 60)
        a, b, ya, yb = train_test_split(x, y, 0.3, seed=1)
        self.assertEqual((len(ya), len(yb)), (70, 30))
        self.assertEqual(int(yb.sum()), 18)
        self.assertFalse(set(a.ravel()) & set(b.ravel()))


if __name__ == "__main__":
    unittest.main()
