import os
import joblib
import pandas as pd
import psycopg2
from flask import Flask, request, jsonify, render_template
from flasgger import Swagger

app = Flask(__name__)
app.config["SWAGGER"] = {"title": "Sleep Disorder Prediction API"}
swagger = Swagger(app)

# Load the trained model and the feature order once, when the API starts
model = joblib.load("models/sleep_model.pkl")
feature_columns = joblib.load("models/feature_columns.pkl")

DB_CONFIG = dict(host=os.environ.get("DB_HOST", "localhost"),
         port=int(os.environ.get("DB_PORT", 5433)),
         dbname="sleep_db", user="melisa", password="password123")


def make_prediction(data):
    # Same preprocessing as in training
    bmi = data["bmi_category"].replace("Normal Weight", "Normal")
    row = {col: 0 for col in feature_columns}
    row["gender"] = {"Male": 0, "Female": 1}[data["gender"]]
    row["age"] = data["age"]
    row["sleep_duration"] = data["sleep_duration"]
    row["quality_of_sleep"] = data["quality_of_sleep"]
    row["physical_activity_level"] = data["physical_activity_level"]
    row["stress_level"] = data["stress_level"]
    row["daily_steps"] = data["daily_steps"]
    row["bmi_category"] = {"Normal": 0, "Overweight": 1, "Obese": 2}[bmi]
    row["systolic_bp"] = data["systolic_bp"]
    row["diastolic_bp"] = data["diastolic_bp"]
    row["heart_rate"] = data["heart_rate"]
    occ_col = "occ_" + data["occupation"]
    if occ_col in row:
        row[occ_col] = 1

    X = pd.DataFrame([row], columns=feature_columns)
    prediction = model.predict(X)[0]
    confidence = model.predict_proba(X).max()
    return {"predicted_disorder": str(prediction),
            "confidence": round(float(confidence), 4)}


@app.route("/", methods=["GET", "POST"])
def home():
    result = None
    if request.method == "POST":
        form = request.form
        data = {
            "gender": form["gender"],
            "occupation": form["occupation"],
            "bmi_category": form["bmi_category"],
            "age": int(form["age"]),
            "sleep_duration": float(form["sleep_duration"]),
            "quality_of_sleep": int(form["quality_of_sleep"]),
            "physical_activity_level": int(form["physical_activity_level"]),
            "stress_level": int(form["stress_level"]),
            "daily_steps": int(form["daily_steps"]),
            "systolic_bp": int(form["systolic_bp"]),
            "diastolic_bp": int(form["diastolic_bp"]),
            "heart_rate": int(form["heart_rate"]),
        }
        result = make_prediction(data)
    return render_template("index.html", result=result, form=request.form)


@app.route("/health", methods=["GET"])
def health():
    """
    Health check
    ---
    responses:
      200:
        description: API is running
    """
    return jsonify({"status": "ok"})


@app.route("/predictions", methods=["GET"])
def get_predictions():
    """
    Get saved predictions from the database (first 20)
    ---
    responses:
      200:
        description: List of predictions joined with person info
    """
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("""
        SELECT p.person_id, p.gender, p.age, pr.predicted_disorder, pr.confidence
        FROM predictions pr
        JOIN persons p ON pr.person_id = p.person_id
        ORDER BY p.person_id
        LIMIT 20;
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    result = [
        {"person_id": r[0], "gender": r[1], "age": r[2],
         "predicted_disorder": r[3], "confidence": float(r[4])}
        for r in rows
    ]
    return jsonify(result)


@app.route("/predict", methods=["POST"])
def predict():
    """
    Predict sleep disorder for a new person
    ---
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          example:
            gender: Female
            age: 50
            occupation: Nurse
            sleep_duration: 6.1
            quality_of_sleep: 6
            physical_activity_level: 90
            stress_level: 8
            daily_steps: 10000
            bmi_category: Overweight
            systolic_bp: 140
            diastolic_bp: 95
            heart_rate: 75
    responses:
      200:
        description: Predicted disorder and confidence
    """
    return jsonify(make_prediction(request.get_json()))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)