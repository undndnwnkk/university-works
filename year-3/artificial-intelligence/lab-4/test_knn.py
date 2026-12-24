import unittest

import numpy as np
import pandas as pd

from knn import (KNNClassifier, MedianImputer, StandardScaler,
                 classification_metrics, confusion_matrix, train_test_split)


class TestKNN(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[0.0, 0], [1, 0], [0, 1], [5, 5], [6, 5], [5, 6]])
        self.y = np.array([0, 0, 0, 1, 1, 1])

    def test_hand_example(self):
        m = KNNClassifier(3).fit(self.x, self.y)
        np.testing.assert_array_equal(m.predict([[0.5, 0.5], [5.5, 5.2]]),
                                      [0, 1])

    def test_k1_memorizes_train(self):
        m = KNNClassifier(1).fit(self.x, self.y)
        np.testing.assert_array_equal(m.predict(self.x), self.y)

    def test_distances_match_bruteforce(self):
        rng = np.random.default_rng(0)
        a, b = rng.normal(size=(30, 4)), rng.normal(size=(7, 4))
        m = KNNClassifier(3).fit(a, np.zeros(30))
        ref = np.array([[np.sqrt(np.sum((p - q) ** 2)) for q in a] for p in b])
        np.testing.assert_allclose(m.distances(b), ref, atol=1e-10)

    def test_neighbors_sorted(self):
        m = KNNClassifier(3).fit(self.x, self.y)
        d, idx = m.kneighbors([[0.0, 0.0]])
        self.assertEqual(idx[0, 0], 0)
        self.assertTrue(np.all(np.diff(d[0]) >= 0))

    def test_tie_broken_by_distance(self):
        x = np.array([[0.0], [1.0], [-3.0], [3.0]])
        y = np.array([0, 1, 1, 0])
        m = KNNClassifier(2).fit(x, y)
        self.assertEqual(m.predict([[0.1]])[0], 0)
        self.assertEqual(m.predict([[0.9]])[0], 1)

    def test_proba(self):
        m = KNNClassifier(6).fit(self.x, self.y)
        np.testing.assert_allclose(m.predict_proba([[0.0, 0.0]]), [0.5])

    def test_errors(self):
        with self.assertRaises(RuntimeError):
            KNNClassifier(3).predict([[0.0, 0.0]])
        with self.assertRaises(ValueError):
            KNNClassifier(10).fit(self.x, self.y)
        with self.assertRaises(ValueError):
            KNNClassifier(0)


class TestHelpers(unittest.TestCase):
    def test_confusion_and_metrics(self):
        y = np.array([0, 0, 0, 1, 1, 1, 1])
        p = np.array([0, 1, 0, 1, 1, 0, 1])
        np.testing.assert_array_equal(confusion_matrix(y, p), [[2, 1], [1, 3]])
        r = classification_metrics(y, p)
        self.assertAlmostEqual(r["accuracy"], 5 / 7)
        self.assertAlmostEqual(r["precision"], 3 / 4)
        self.assertAlmostEqual(r["recall"], 3 / 4)
        self.assertAlmostEqual(r["f1"], 3 / 4)

    def test_stratified_split(self):
        x = np.arange(100).reshape(-1, 1)
        y = np.array([0] * 70 + [1] * 30)
        a, b, ya, yb = train_test_split(x, y, test_size=0.2, seed=0)
        self.assertEqual((len(ya), len(yb)), (80, 20))
        self.assertEqual(int(yb.sum()), 6)
        self.assertFalse(set(a.ravel()) & set(b.ravel()))

    def test_scaler_and_imputer_use_train(self):
        sc = StandardScaler().fit(np.array([[0.0], [2.0]]))
        np.testing.assert_allclose(sc.transform([[4.0]]), [[3.0]])
        imp = MedianImputer().fit(pd.DataFrame({"a": [1.0, 2, 10]}))
        out = imp.transform(pd.DataFrame({"a": [np.nan, 5.0]}))
        self.assertEqual(out["a"].tolist(), [2.0, 5.0])


if __name__ == "__main__":
    unittest.main()
