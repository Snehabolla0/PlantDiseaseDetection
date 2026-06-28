from flask import Flask, render_template, request, send_file
from database import (
    create_database,
    save_prediction,
    get_predictions,
    get_dashboard_stats,
    get_disease_counts,
    get_recent_predictions
)
from disease_info import DISEASE_INFO
from predict import predict_disease
from report_generator import generate_report
import os

app = Flask(__name__)

create_database()

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    if "image" not in request.files:
        return "No image uploaded!"

    image = request.files["image"]

    if image.filename == "":
        return "No file selected!"

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], image.filename)
    image.save(filepath)

    prediction, confidence = predict_disease(filepath)

    info = DISEASE_INFO.get(
        prediction,
        {
            "plant": "Unknown",
            "disease": prediction,
            "description": "No information available.",
            "symptoms": [],
            "prevention": [],
            "treatment": []
        }
    )

    save_prediction(
    info["plant"],
    info["disease"],
    confidence,
    filepath
   )
    pdf_path = generate_report(info, confidence)

    return render_template(
        "result.html",
        prediction=prediction,
        confidence=confidence,
        image_path=filepath,
        info=info,
        pdf_path=pdf_path
    )


@app.route("/history")
def history():

    predictions = get_predictions()

    return render_template(
        "history.html",
        predictions=predictions
    )


@app.route("/dashboard")
def dashboard():

    stats = get_dashboard_stats()

    disease_data = get_disease_counts()

    recent = get_recent_predictions()

    labels = [row[0] for row in disease_data]

    values = [row[1] for row in disease_data]

    return render_template(
        "dashboard.html",
        stats=stats,
        labels=labels,
        values=values,
        recent=recent
    )


@app.route("/download_report")
def download_report():

    reports_folder = "static/reports"

    files = sorted(
        os.listdir(reports_folder),
        reverse=True
    )

    latest = os.path.join(reports_folder, files[0])

    return send_file(
        latest,
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(debug=True)