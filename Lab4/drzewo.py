from numbers import Integral

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.validation import check_array, check_is_fitted, check_X_y


def entropy(p):
    """Entropia I(U) = -sum f_i ln f_i dla dwóch klas (0 ln 0 = 0)."""
    p = np.asarray(p, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        result = -(p * np.log(p) + (1 - p) * np.log(1 - p))
    return np.nan_to_num(result)


def gini(p):
    p = np.asarray(p, dtype=float)
    return 2 * p * (1 - p)


IMPURITY = {"entropy": entropy, "gini": gini}


class Node:
    def __init__(self, probability):
        self.probability = probability
        self.feature = None
        self.threshold = None
        self.left = None
        self.right = None


class DecisionTreeClassifier(ClassifierMixin, BaseEstimator):

    def __init__(
        self,
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        criterion="entropy",
    ):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_samples_leaf = min_samples_leaf
        self.criterion = criterion

    def fit(self, X, y):
        for name, value, minimum in (
            ("min_samples_split", self.min_samples_split, 2),
            ("min_samples_leaf", self.min_samples_leaf, 1),
        ):
            if (
                isinstance(value, bool)
                or not isinstance(value, Integral)
                or value < minimum
            ):
                raise ValueError(f"{name} must be an integer >= {minimum}")
        if self.max_depth is not None and (
            isinstance(self.max_depth, bool)
            or not isinstance(self.max_depth, Integral)
            or self.max_depth < 1
        ):
            raise ValueError("max_depth must be None or an integer >= 1")
        if self.criterion not in IMPURITY:
            raise ValueError(f"criterion must be one of {sorted(IMPURITY)}")

        X, y = check_X_y(X, y, dtype=float)
        if not np.array_equal(np.unique(y), [0, 1]):
            raise ValueError("Target must contain both classes: 0 and 1")
        self.classes_ = np.array([0, 1])
        self.n_features_in_ = X.shape[1]
        self._impurity = IMPURITY[self.criterion]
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
        parent_impurity = self._impurity(total / n)
        positions = np.arange(1, n)
        for feature in range(X.shape[1]):
            order = np.argsort(X[:, feature], kind="stable")
            values = X[order, feature]
            # Próg dopuszczalny tylko między różnymi wartościami i przy zachowaniu min_samples_leaf.
            valid = (
                (values[:-1] < values[1:])
                & (positions >= self.min_samples_leaf)
                & (n - positions >= self.min_samples_leaf)
            )
            if not np.any(valid):
                continue
            left_ones = np.cumsum(y[order])[:-1]
            right_ones = total - left_ones
            children_impurity = (
                positions * self._impurity(left_ones / positions)
                + (n - positions) * self._impurity(right_ones / (n - positions))
            ) / n
            gains = parent_impurity - children_impurity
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
            raise ValueError(
                f"Expected {self.n_features_in_} features, got {X.shape[1]}"
            )
        results = np.empty(len(X))
        for i, row in enumerate(X):
            node = self.root_
            while node.feature is not None:
                node = node.left if row[node.feature] <= node.threshold else node.right
            results[i] = node.probability
        return np.column_stack((1 - results, results))

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)

    def get_depth(self):
        check_is_fitted(self, "root_")

        def depth(node):
            return (
                0
                if node.feature is None
                else 1 + max(depth(node.left), depth(node.right))
            )

        return depth(self.root_)

    def get_n_leaves(self):
        check_is_fitted(self, "root_")

        def leaves(node):
            return 1 if node.feature is None else leaves(node.left) + leaves(node.right)

        return leaves(self.root_)
