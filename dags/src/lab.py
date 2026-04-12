import pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report


FEATURES = ["temperature", "vibration", "pressure", "humidity", "rpm"]
TARGET = "failure_status"


def load_data():
    """Load IoT sensor training data from CSV and serialize."""
    df = pd.read_csv("/opt/airflow/dags/data/file.csv")
    print(f"Loaded {len(df)} records with columns: {list(df.columns)}")
    return pickle.dumps(df)


def data_preprocessing(data):
    """Clean data, encode labels, and serialize feature matrix + target."""
    df = pickle.loads(data)

    # Drop rows with nulls
    df = df.dropna()

    # Encode target labels: normal=0, warning=1, critical=2
    le = LabelEncoder()
    df[TARGET] = le.fit_transform(df[TARGET])

    X = df[FEATURES].values
    y = df[TARGET].values

    print(f"Classes after encoding: {list(le.classes_)}")
    return pickle.dumps({"X": X, "y": y, "classes": list(le.classes_)})


def build_save_model(data, filename):
    """Train a Random Forest classifier and save it to disk."""
    payload = pickle.loads(data)
    X, y = payload["X"], payload["y"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(X_train, y_train)

    # Evaluate on held-out split
    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, target_names=payload["classes"])
    print("Training evaluation:\n", report)

    model_path = f"/opt/airflow/dags/model/{filename}"
    with open(model_path, "wb") as f:
        pickle.dump({"model": model, "classes": payload["classes"]}, f)

    return pickle.dumps({"report": report, "model_path": model_path})


def evaluate_model(data, filename):
    """Load saved model and run predictions on the test CSV."""
    model_path = f"/opt/airflow/dags/model/{filename}"
    with open(model_path, "rb") as f:
        payload = pickle.load(f)

    model = payload["model"]
    classes = payload["classes"]

    test_df = pd.read_csv("/opt/airflow/dags/data/test.csv")
    test_df = test_df.dropna()

    le = LabelEncoder()
    le.fit(classes)
    y_true = le.transform(test_df[TARGET])
    X_test = test_df[FEATURES].values

    y_pred = model.predict(X_test)
    probabilities = model.predict_proba(X_test)

    report = classification_report(y_true, y_pred, target_names=classes)
    print("Test set evaluation:\n", report)

    results = []
    for i, (pred, probs) in enumerate(zip(y_pred, probabilities)):
        results.append({
            "record": i + 1,
            "predicted": classes[pred],
            "confidence": round(float(max(probs)), 3),
        })

    print("Predictions:", results)
    return results
