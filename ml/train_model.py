import pandas as pd
import psycopg2

# 1. Connect to PostgreSQL in Docker (port 5433)
conn = psycopg2.connect(host="localhost", port=5433, dbname="sleep_db",
                        user="melisa", password="password123")

# 2. Read the data from 4 tables with a SQL JOIN
query = """
SELECT p.person_id, p.gender, p.age, o.occupation_name,
       l.sleep_duration, l.quality_of_sleep, l.physical_activity_level,
       l.stress_level, l.daily_steps,
       h.bmi_category, h.systolic_bp, h.diastolic_bp, h.heart_rate,
       h.sleep_disorder
FROM persons p
JOIN occupations o    ON p.occupation_id = o.occupation_id
JOIN lifestyle l      ON p.person_id = l.person_id
JOIN health_metrics h ON p.person_id = h.person_id
ORDER BY p.person_id;
"""
cur = conn.cursor()
cur.execute(query)
columns = [desc[0] for desc in cur.description]
df = pd.DataFrame(cur.fetchall(), columns=columns)

# 4. Preprocessing
# 4a. Merge "Normal Weight" into "Normal" (same meaning)
df["bmi_category"] = df["bmi_category"].replace("Normal Weight", "Normal")

# 4b. sleep_duration comes from SQL as Decimal, convert it to float
df["sleep_duration"] = df["sleep_duration"].astype(float)

# 4c. Encode text columns as numbers
df["gender"] = df["gender"].map({"Male": 0, "Female": 1})
df["bmi_category"] = df["bmi_category"].map({"Normal": 0, "Overweight": 1, "Obese": 2})
df = pd.get_dummies(df, columns=["occupation_name"], prefix="occ", dtype=int)

# 4d. Split features (X) and target (y)
X = df.drop(columns=["person_id", "sleep_disorder"])
y = df["sleep_disorder"]

# 5. Train / test split (80% train, 20% test)
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 6. Train the Random Forest model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 7. Evaluate on the test set
y_pred = model.predict(X_test)
print("Accuracy:", round(accuracy_score(y_test, y_pred), 4))
print(classification_report(y_test, y_pred))
print(confusion_matrix(y_test, y_pred))

# 8. Predict for all persons and write results to the predictions table
all_preds = model.predict(X)
all_conf = model.predict_proba(X).max(axis=1)

cur.execute("DELETE FROM predictions;")  # avoid duplicates on re-run

insert_sql = """
INSERT INTO predictions (person_id, predicted_disorder, confidence, model_name)
VALUES (%s, %s, %s, %s);
"""
for pid, pred, conf in zip(df["person_id"], all_preds, all_conf):
    cur.execute(insert_sql, (int(pid), str(pred), round(float(conf), 4), "RandomForest"))

conn.commit()
print(len(all_preds), "predictions written to the database")

cur.close()
conn.close()

# 9. Save the trained model and the feature column order for the API
import os
import joblib

os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/sleep_model.pkl")
joblib.dump(list(X.columns), "models/feature_columns.pkl")
print("Model saved to models/sleep_model.pkl")