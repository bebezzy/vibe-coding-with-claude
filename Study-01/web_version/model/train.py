# Created: 2026-03-10 14:29
"""
Train an SVM model on sklearn's digits dataset and save it as model.pkl.
Run this script once before starting the server if model.pkl is missing.
"""

import pickle
from sklearn import datasets, svm
from sklearn.preprocessing import StandardScaler

def train_and_save(output_path: str = "model/model.pkl"):
    print("[Train] Loading digits dataset...")
    digits = datasets.load_digits()
    X, y = digits.data, digits.target

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    clf = svm.SVC(kernel="rbf", gamma=0.001, C=10, probability=True)
    clf.fit(X_scaled, y)

    acc = clf.score(X_scaled, y)
    print(f"[Train] Accuracy: {acc:.4f}")

    with open(output_path, "wb") as f:
        pickle.dump((clf, scaler), f)
    print(f"[Train] Model saved to '{output_path}'")

if __name__ == "__main__":
    train_and_save()
