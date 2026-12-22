import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    GridSearchCV,
    RepeatedStratifiedKFold,
    StratifiedKFold,
    cross_validate,
    train_test_split,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from drzewo import DecisionTreeClassifier

SEED = 42
QUALITY_THRESHOLD = 6


def load_data(path="winequality-red.csv"):
    data = pd.read_csv(path, sep=";")
    data = data.drop_duplicates().reset_index(drop=True)
    X = data.drop(columns="quality")
    y = (data["quality"] >= QUALITY_THRESHOLD).astype(int)
    return data, X, y


def study_parameter(name, values, X, y, cv, base_params=None):
    rows = []
    for value in values:
        params = {**(base_params or {}), name: value}
        scores = cross_validate(
            DecisionTreeClassifier(**params),
            X,
            y,
            cv=cv,
            scoring=("accuracy", "f1"),
            return_train_score=True,
        )
        rows.append(
            {
                name: "None" if value is None else value,
                "train_acc": scores["train_accuracy"].mean(),
                "cv_acc": scores["test_accuracy"].mean(),
                "cv_acc_std": scores["test_accuracy"].std(),
                "cv_f1": scores["test_f1"].mean(),
            }
        )
    return pd.DataFrame(rows)


PARAMETER_LABELS = {
    "max_depth": "maksymalna głębokość drzewa",
    "min_samples_split": "minimalna liczba przykładów do podziału",
    "min_samples_leaf": "minimalna liczba przykładów w liściu",
    "criterion": "kryterium podziału",
}
VALUE_LABELS = {"None": "brak", "entropy": "entropia", "gini": "indeks Giniego"}


def plot_parameter(result, name, filename):
    x = result[name].astype(str).replace(VALUE_LABELS)
    label = PARAMETER_LABELS[name]
    plt.figure(figsize=(7, 4))
    plt.plot(x, result["train_acc"], "o-", label="zbiór trenujący")
    plt.errorbar(
        x,
        result["cv_acc"],
        yerr=result["cv_acc_std"],
        fmt="o-",
        capsize=3,
        label="walidacja krzyżowa (5-krotna)",
    )
    plt.xlabel(f"{label} ({name})")
    plt.ylabel("dokładność")
    plt.gca().yaxis.set_major_formatter(
        lambda value, _: f"{value:.2f}".replace(".", ",")
    )
    plt.title(f"Dokładność drzewa a {label}")
    plt.grid(alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(filename, dpi=120)
    plt.close()


def evaluate(model, X_test, y_test):
    predictions = model.predict(X_test)
    return {
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions),
        "recall": recall_score(y_test, predictions),
        "f1": f1_score(y_test, predictions),
        "roc_auc": roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]),
    }


def main():
    pd.set_option("display.float_format", "{:.4f}".format)
    pd.set_option("display.width", 120)

    data, X, y = load_data()
    print(f"Liczba próbek: {len(data)}, liczba atrybutów: {X.shape[1]}")
    print("Rozkład quality:", data["quality"].value_counts().sort_index().to_dict())
    print(
        f"Rozkład klas po dyskretyzacji (quality >= {QUALITY_THRESHOLD}):",
        y.value_counts().sort_index().to_dict(),
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y
    )
    print(f"Zbiór trenujący: {len(X_train)}, zbiór testowy: {len(X_test)}\n")
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    studies = {
        "max_depth": (list(range(1, 16)) + [None], {}),
        "min_samples_split": ([2, 5, 10, 20, 40, 80, 160], {}),
        "min_samples_leaf": ([1, 2, 5, 10, 20, 40, 80], {}),
        "criterion": (["entropy", "gini"], {}),
    }
    for name, (values, base_params) in studies.items():
        result = study_parameter(name, values, X_train, y_train, cv, base_params)
        print(f"=== Wpływ {name} (pozostałe hiperparametry domyślne) ===")
        print(result.to_string(index=False), "\n")
        plot_parameter(result, name, f"wplyw_{name}.png")

    tree_search = GridSearchCV(
        DecisionTreeClassifier(),
        {
            "max_depth": [3, 5, 7, 9, 12, None],
            "min_samples_split": [2, 10, 40],
            "min_samples_leaf": [1, 5, 10, 20],
            "criterion": ["entropy", "gini"],
        },
        cv=cv,
        scoring="accuracy",
        n_jobs=-1,
    ).fit(X_train, y_train)
    print("=== Strojenie drzewa (GridSearchCV) ===")
    print("Najlepsze hiperparametry:", tree_search.best_params_)
    print(f"CV accuracy: {tree_search.best_score_:.4f}")
    best_tree = tree_search.best_estimator_
    print(
        f"Głębokość: {best_tree.get_depth()}, liczba liści: {best_tree.get_n_leaves()}\n"
    )

    logreg_search = GridSearchCV(
        make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        {"logisticregression__alpha": [0.01, 0.1, 1, 10, 100, 1000]},
        cv=cv,
        scoring="accuracy",
        n_jobs=-1,
    ).fit(X_train, y_train)
    print("=== Model bazowy: regresja logistyczna ===")
    print("Najlepsze hiperparametry:", logreg_search.best_params_)
    print(f"CV accuracy: {logreg_search.best_score_:.4f}\n")

    models = {
        "Drzewo (strojone)": best_tree,
        "Drzewo (max_depth=3)": DecisionTreeClassifier(max_depth=3).fit(
            X_train, y_train
        ),
        "Regresja logistyczna": logreg_search.best_estimator_,
        "Klasa większościowa": DummyClassifier(strategy="most_frequent").fit(
            X_train, y_train
        ),
    }
    print("=== Porównanie na zbiorze testowym ===")
    comparison = pd.DataFrame(
        {name: evaluate(model, X_test, y_test) for name, model in models.items()}
    ).T
    print(comparison.to_string(), "\n")
    for name, model in models.items():
        print(
            f"Macierz pomyłek – {name}:\n{confusion_matrix(y_test, model.predict(X_test))}"
        )

    # Jeden podział train/test daje wynik o dużej wariancji, więc porównujemy też w powtarzanej CV.
    repeated_cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=SEED)
    print(
        "\n=== Porównanie w powtarzanej walidacji krzyżowej 5x5 (zbiór trenujący) ==="
    )
    for name, model in models.items():
        scores = cross_validate(
            model,
            X_train,
            y_train,
            cv=repeated_cv,
            scoring=("accuracy", "f1"),
            n_jobs=-1,
        )
        print(
            f"{name:25s} accuracy = {scores['test_accuracy'].mean():.4f} +/- "
            f"{scores['test_accuracy'].std():.4f}, f1 = {scores['test_f1'].mean():.4f}"
        )


if __name__ == "__main__":
    main()
