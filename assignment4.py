"""CSCI 49376 Assignment 4: distributed Random Forest and KNN (3 mappers, 1 reducer).

Run:  python assignment4.py          (data.csv must be in the same folder)
Needs: numpy, pandas
"""
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

SEED = 42
N_MAPPERS = 3
N_TIMING_RUNS = 5


def stratified_split(X, y, test_size):
    """Random split that keeps the B/M proportion the same in both sets."""
    rng = np.random.default_rng(SEED)
    train_idx, test_idx = [], []
    for label in (0, 1):
        idx = rng.permutation(np.where(y == label)[0])
        n_test = round(len(idx) * test_size)
        test_idx.extend(idx[:n_test])
        train_idx.extend(idx[n_test:])
    train_idx = rng.permutation(train_idx)
    test_idx = rng.permutation(test_idx)
    return X[train_idx], X[test_idx], y[train_idx], y[test_idx]


# ---------- Part 1: preprocessing ----------
def preprocess(path="data.csv"):
    df = pd.read_csv(path)
    df = df.drop(columns=["id", "Unnamed: 32"], errors="ignore")
    y = df.pop("diagnosis").map({"B": 0, "M": 1}).to_numpy()
    X = df.to_numpy(dtype=float)
    X_train, X_test, y_train, y_test = stratified_split(X, y, 0.30)
    # Z-score using TRAINING statistics only (avoids data leakage)
    mu, sigma = X_train.mean(axis=0), X_train.std(axis=0)
    return (X_train - mu) / sigma, (X_test - mu) / sigma, y_train, y_test


# ---------- Shared reducer ----------
def reducer(mapper_outputs):
    """Majority vote of the three mappers' 0/1 predictions for each test row."""
    votes = np.sum(mapper_outputs, axis=0)
    return (votes > len(mapper_outputs) / 2).astype(int)


# ---------- Decision Tree (entropy) ----------
def entropy(p):
    """H = -sum p_c log2 p_c for two classes; p is the fraction of class 1."""
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return -(p * np.log2(p) + (1 - p) * np.log2(1 - p))


def best_split(X, y, features):
    """Return (weighted entropy, feature, threshold) of the best split, or None."""
    n, best = len(y), None
    for f in features:
        order = np.argsort(X[:, f])
        values, labels = X[order, f], y[order]
        # positions where a threshold can separate two different values
        cut = np.where(values[1:] > values[:-1])[0] + 1
        if len(cut) == 0:
            continue
        ones = np.cumsum(labels)
        left = ones[cut - 1] / cut
        right = (ones[-1] - ones[cut - 1]) / (n - cut)
        score = (cut * entropy(left) + (n - cut) * entropy(right)) / n
        i = np.argmin(score)
        if best is None or score[i] < best[0]:
            best = (score[i], f, (values[cut[i] - 1] + values[cut[i]]) / 2)
    return best


def build_tree(X, y, rng, n_features=5):
    """Grow until leaves are pure. A leaf is 0 or 1; a node is a tuple."""
    if y.min() == y.max():
        return int(y[0])
    features = rng.choice(X.shape[1], n_features, replace=False)  # new at each node
    split = best_split(X, y, features)
    if split is None:  # chosen features are all constant here
        return int(y.mean() > 0.5)
    _, f, t = split
    mask = X[:, f] <= t
    return (f, t, build_tree(X[mask], y[mask], rng, n_features),
            build_tree(X[~mask], y[~mask], rng, n_features))


def predict_one(node, x):
    while isinstance(node, tuple):
        f, t, left, right = node
        node = left if x[f] <= t else right
    return node


# ---------- Part 2: Random Forest ----------
def rf_mapper(task):
    """Train one entropy tree on one bootstrap sample and classify the test set."""
    X_boot, y_boot, X_test, seed = task
    tree = build_tree(X_boot, y_boot, np.random.default_rng(seed))
    return np.array([predict_one(tree, x) for x in X_test])


def random_forest(X_train, y_train, X_test):
    rng = np.random.default_rng(SEED)
    n = len(X_train)
    tasks = []
    for m in range(N_MAPPERS):
        idx = rng.integers(0, n, size=n)  # sampling WITH replacement
        tasks.append((X_train[idx], y_train[idx], X_test, SEED + m))
    with Pool(N_MAPPERS) as pool:
        outputs = pool.map(rf_mapper, tasks)
    return reducer(outputs)


# ---------- Part 3: KNN ----------
def knn_mapper(task):
    """Hand-written KNN on one partition of the training data."""
    X_part, y_part, X_test, k = task
    preds = []
    for x in X_test:
        dist = np.sqrt(np.sum((X_part - x) ** 2, axis=1))     # Euclidean distance
        nearest = np.argsort(dist, kind="stable")[:k]         # K nearest
        preds.append(int(np.sum(y_part[nearest]) > k / 2))    # local majority
    return np.array(preds)


def distributed_knn(X_train, y_train, X_test, k):
    rng = np.random.default_rng(SEED)
    # shuffle, then cut into 3 non-overlapping, nearly equal partitions
    parts = np.array_split(rng.permutation(len(X_train)), N_MAPPERS)
    tasks = [(X_train[p], y_train[p], X_test, k) for p in parts]
    with Pool(N_MAPPERS) as pool:
        outputs = pool.map(knn_mapper, tasks)
    return reducer(outputs)


# ---------- Part 4: evaluation ----------
def evaluate(y_true, y_pred):
    tp = int(np.sum((y_true == 1) & (y_pred == 1)))
    tn = int(np.sum((y_true == 0) & (y_pred == 0)))
    fp = int(np.sum((y_true == 0) & (y_pred == 1)))
    fn = int(np.sum((y_true == 1) & (y_pred == 0)))
    acc = (tp + tn) / len(y_true)
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return tn, fp, fn, tp, acc, prec, rec, f1


def main():
    X_train, X_test, y_train, y_test = preprocess()
    print(f"Train: {len(y_train)}  Test: {len(y_test)} "
          f"(B={np.sum(y_test == 0)}, M={np.sum(y_test == 1)})")

    experiments = [("Random Forest (3 Trees)",
                    lambda: random_forest(X_train, y_train, X_test))]
    for k in (3, 5, 7):
        experiments.append((f"Distributed KNN (K = {k})",
                            lambda k=k: distributed_knn(X_train, y_train, X_test, k)))

    rows = []
    for name, run in experiments:
        times = []
        for _ in range(N_TIMING_RUNS):  # includes process startup
            start = time.perf_counter()
            y_pred = run()
            times.append(time.perf_counter() - start)
        tn, fp, fn, tp, acc, prec, rec, f1 = evaluate(y_test, y_pred)
        print(f"\n{name}\n              Pred B  Pred M")
        print(f"  Actual B    {tn:6d}  {fp:6d}\n  Actual M    {fn:6d}  {tp:6d}")
        rows.append((name, acc, prec, rec, f1, np.median(times)))

    table = pd.DataFrame(rows, columns=["Classifier", "Accuracy", "Precision",
                                        "Recall", "F1-Score", "Time (s)"])
    print("\n" + table.to_string(index=False, float_format="%.4f"))


if __name__ == "__main__":
    main()