import sqlite3

DATABASE = "predictions.db"


def create_database():
    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        plant TEXT,

        disease TEXT,

        confidence REAL,

        image TEXT,

        date TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    conn.commit()

    conn.close()


def save_prediction(plant, disease, confidence, image):

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO predictions
        (plant,disease,confidence,image)
        VALUES(?,?,?,?)
        """,
        (plant, disease, confidence, image)
    )

    conn.commit()

    conn.close()


def get_predictions():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("""
    SELECT *
    FROM predictions
    ORDER BY date DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data
def get_dashboard_stats():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total_predictions = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT plant) FROM predictions")
    total_plants = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT disease) FROM predictions")
    total_diseases = cursor.fetchone()[0]

    cursor.execute("SELECT ROUND(AVG(confidence),2) FROM predictions")
    avg_confidence = cursor.fetchone()[0]

    conn.close()

    return {
        "total_predictions": total_predictions,
        "total_plants": total_plants,
        "total_diseases": total_diseases,
        "avg_confidence": avg_confidence if avg_confidence else 0
    }
def get_disease_counts():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT disease, COUNT(*)
        FROM predictions
        GROUP BY disease
        ORDER BY COUNT(*) DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data


def get_recent_predictions(limit=5):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT plant, disease, confidence, date
        FROM predictions
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    data = cursor.fetchall()

    conn.close()

    return data