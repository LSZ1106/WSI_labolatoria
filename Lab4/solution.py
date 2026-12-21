from numbers import Integral

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.metrics import accuracy_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.utils.validation import check_array, check_is_fitted, check_X_y

SEED = 42


class Node:
    def __init__(self, probability):
        self.probability = probability
        self.feature = None
        self.threshold = None
        self.left = None
        self.right = None


class DecisionTreeClassifier(ClassifierMixin, BaseEstimator):
    def __init__(self, max_depth=None, min_samples_split=2, min_samples_leaf=1):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_samples_leaf = min_samples_leaf

    def fit(self, X, y):
        for name, value, minimum in (
            ("min_samples_split", self.min_samples_split, 2),
            ("min_samples_leaf", self.min_samples_leaf, 1),
        ):
            if isinstance(value, bool) or not isinstance(value, Integral) or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")
        if self.max_depth is not None and (
            isinstance(self.max_depth, bool)
            or not isinstance(self.max_depth, Integral)
            or self.max_depth < 1
        ):
            raise ValueError("max_depth must be None or an integer >= 1")

        X, y = check_X_y(X, y, dtype=float)
        if not np.array_equal(np.unique(y), [0, 1]):
            raise ValueError("Target must contain both classes: 0 and 1")
        self.classes_ = np.array([0, 1])
        self.n_features_in_ = X.shape[1]
        self.root_ = self._build(X, y.astype(int), 0)
        return self

    def _build(self, X, y, depth):
        node = Node(float(np.mean(y)))
        n = len(y)
        if (
            np.all(y == y[0])
            or n < self.min_samples_split
            or n < 2 * self.min_samples_leaf
            or (self.max_depth is not None and depth >= self.max_depth)
        ):
            return node

        best_gain = 1e-12
        best_split = None
        total = np.sum(y)
        gini = 2 * (total / n) * (1 - total / n)
        for feature in range(X.shape[1]):
            order = np.argsort(X[:, feature], kind="stable")
            values = X[order, feature]
            positions = np.arange(1, n)
            valid = (
                (values[:-1] < values[1:])
                & (positions >= self.min_samples_leaf)
                & (n - positions >= self.min_samples_leaf)
            )
            if not np.any(valid):
                continue
            left_ones = np.cumsum(y[order])[:-1]
            right_ones = total - left_ones
            p_left = left_ones / positions
            p_right = right_ones / (n - positions)
            gains = gini - (
                positions * 2 * p_left * (1 - p_left)
                + (n - positions) * 2 * p_right * (1 - p_right)
            ) / n
            gains[~valid] = -np.inf
            index = int(np.argmax(gains))
            if gains[index] > best_gain:
                best_gain = gains[index]
                threshold = values[index] / 2 + values[index + 1] / 2
                best_split = (feature, threshold)

        if best_split is None:
            return node
        feature, threshold = best_split
        mask = X[:, feature] <= threshold
        node.feature = feature
        node.threshold = float(threshold)
        node.left = self._build(X[mask], y[mask], depth + 1)
        node.right = self._build(X[~mask], y[~mask], depth + 1)
        return node

    def predict_proba(self, X):
        check_is_fitted(self, "root_")
        X = check_array(X, dtype=float)
        if X.shape[1] != self.n_features_in_:
            raise ValueError(f"Expected {self.n_features_in_} features, got {X.shape[1]}")
        results = np.empty(len(X))
        for i, row in enumerate(X):
            node = self.root_
            while node.feature is not None:
                node = node.left if row[node.feature] <= node.threshold else node.right
            results[i] = node.probability
        return np.column_stack((1 - results, results))

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


if __name__ == "__main__":
    data = pd.read_csv("winequality-red.csv", sep=";")
    X = data.drop(columns="quality")
    y = (data["quality"] >= 6).astype(int)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y
    )
    validation = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    for max_depth in (2, 4, 6, 8, None):
        model = DecisionTreeClassifier(max_depth=max_depth)
        scores = cross_val_score(model, X_train, y_train, cv=validation)
        print(f"max_depth={max_depth}: CV accuracy = {scores.mean():.4f} +/- {scores.std():.4f}")

    model = DecisionTreeClassifier(max_depth=6).fit(X_train, y_train)
    print(f"Test accuracy (max_depth=6): {accuracy_score(y_test, model.predict(X_test)):.4f}")
