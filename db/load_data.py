import pandas as pd
import psycopg2

# 1. Read the CSV (only used once for the initial load)
df = pd.read_csv("data/Sleep_health_and_lifestyle_dataset.csv")
df["Sleep Disorder"] = df["Sleep Disorder"].fillna("None")

# 2. Split "126/83" into two numbers (1NF)
df[["systolic", "diastolic"]] = df["Blood Pressure"].str.split("/", expand=True).astype(int)

# 3. Connect to PostgreSQL in Docker
conn = psycopg2.connect(host="localhost", port=5433, dbname="sleep_db",
                        user="melisa", password="password123")
cur = conn.cursor()

# 4. Insert unique occupations and keep their ids
occ_ids = {}
for name in df["Occupation"].unique():
    cur.execute("INSERT INTO occupations (occupation_name) VALUES (%s) RETURNING occupation_id", (name,))
    occ_ids[name] = cur.fetchone()[0]

# 5. Insert every person into the other three tables
for _, r in df.iterrows():
    pid = int(r["Person ID"])
    cur.execute("INSERT INTO persons VALUES (%s, %s, %s, %s)",
                (pid, r["Gender"], int(r["Age"]), occ_ids[r["Occupation"]]))
    cur.execute("INSERT INTO lifestyle VALUES (%s, %s, %s, %s, %s, %s)",
                (pid, float(r["Sleep Duration"]), int(r["Quality of Sleep"]),
                 int(r["Physical Activity Level"]), int(r["Stress Level"]), int(r["Daily Steps"])))
    cur.execute("INSERT INTO health_metrics VALUES (%s, %s, %s, %s, %s, %s)",
                (pid, r["BMI Category"], int(r["systolic"]), int(r["diastolic"]),
                 int(r["Heart Rate"]), r["Sleep Disorder"]))

conn.commit()
cur.close()
conn.close()
print(f"Loaded {len(df)} persons and {len(occ_ids)} occupations.")