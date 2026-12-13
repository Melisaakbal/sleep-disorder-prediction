# Sleep Disorder Prediction System

A database + machine learning project that predicts sleep disorders (None, Sleep Apnea, Insomnia) from health and lifestyle data.

The data is stored in a PostgreSQL database running in Docker. The model reads the data with a SQL JOIN, trains a Random Forest classifier, and writes its predictions back to the database. A Flask REST API serves the predictions and a simple web form.

## Dataset

Kaggle - Sleep Health and Lifestyle Dataset (374 people, 3 classes).

## Tech Stack

- **Database:** PostgreSQL (Docker container)
- **Machine Learning:** Python, pandas, scikit-learn (RandomForestClassifier)
- **Backend:** Flask REST API
- **API Documentation:** Swagger (flasgger) and Postman
- **Frontend:** HTML form (Flask template)
- **Deployment:** Dockerfile

## Database Schema

5 tables (normalized, blood pressure split into systolic and diastolic):

| Table | Description |
|---|---|
| occupations | Unique job names |
| persons | Gender, age, occupation |
| lifestyle | Sleep duration, sleep quality, activity, stress, daily steps |
| health_metrics | BMI category, blood pressure, heart rate, sleep disorder |
| predictions | Model predictions with confidence and model name |

## Workflow

![Workflow Diagram](docs/workflow_diagram.png)

## Project Structure

```
sleep-disorder-prediction/
├── app/
│   ├── app.py              # Flask API
│   └── templates/
│       └── index.html      # Web form
├── data/                   # Original CSV
├── db/
│   ├── schema.sql          # Table definitions
│   └── load_data.py        # Loads the CSV into the database
├── docs/
│   └── workflow_diagram.png
├── ml/
│   └── train_model.py      # Reads from DB, trains model, writes predictions
├── models/                 # Saved model (.pkl)
├── Dockerfile
└── requirements.txt
```

## How to Run

**1. Start the database**

```
docker run -d --name sleep-db -e POSTGRES_USER=melisa -e POSTGRES_PASSWORD=password123 -e POSTGRES_DB=sleep_db -p 5433:5432 postgres
```

Port 5433 is used because 5432 was already taken by a local PostgreSQL.

**2. Create the tables and load the data**

```
docker exec -i sleep-db psql -U melisa -d sleep_db < db/schema.sql
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python db/load_data.py
```

**3. Train the model and write predictions to the database**

```
python ml/train_model.py
```

**4. Run the API**

```
python app/app.py
```

Or with Docker:

```
docker build -t sleep-api .
docker run -d --name sleep-api -p 5001:5001 -e DB_HOST=host.docker.internal -e DB_PORT=5433 sleep-api
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Web form for a new prediction |
| GET | /health | Checks that the API is running |
| GET | /predictions | First 20 predictions from the database (JOIN with persons) |
| POST | /predict | Predicts the sleep disorder for a new person (JSON) |

Swagger UI: http://localhost:5001/apidocs

## Results

Random Forest (100 trees, 80/20 stratified split): **test accuracy 0.96** (3 errors out of 75 test samples).
