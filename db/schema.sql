-- Sleep Disorder Prediction System - Database Schema

CREATE TABLE occupations (
    occupation_id   SERIAL PRIMARY KEY,
    occupation_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE persons (
    person_id     INT PRIMARY KEY,
    gender        VARCHAR(10) NOT NULL,
    age           INT NOT NULL CHECK (age > 0),
    occupation_id INT NOT NULL REFERENCES occupations(occupation_id)
);

CREATE TABLE lifestyle (
    person_id               INT PRIMARY KEY REFERENCES persons(person_id) ON DELETE CASCADE,
    sleep_duration          NUMERIC(3,1) NOT NULL,
    quality_of_sleep        INT NOT NULL CHECK (quality_of_sleep BETWEEN 1 AND 10),
    physical_activity_level INT NOT NULL,
    stress_level            INT NOT NULL CHECK (stress_level BETWEEN 1 AND 10),
    daily_steps             INT NOT NULL
);

CREATE TABLE health_metrics (
    person_id      INT PRIMARY KEY REFERENCES persons(person_id) ON DELETE CASCADE,
    bmi_category   VARCHAR(20) NOT NULL,
    systolic_bp    INT NOT NULL,
    diastolic_bp   INT NOT NULL,
    heart_rate     INT NOT NULL,
    sleep_disorder VARCHAR(20) NOT NULL
);

CREATE TABLE predictions (
    prediction_id      SERIAL PRIMARY KEY,
    person_id          INT REFERENCES persons(person_id) ON DELETE CASCADE,
    predicted_disorder VARCHAR(20) NOT NULL,
    confidence         NUMERIC(5,4),
    model_name         VARCHAR(50) NOT NULL,
    created_at         TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_persons_occupation ON persons(occupation_id);
CREATE INDEX idx_predictions_person ON predictions(person_id);