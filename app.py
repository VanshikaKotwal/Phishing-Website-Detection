from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import pickle
import re

app = Flask(__name__)
CORS(app, origins=[os.environ.get("FRONTEND_URL", "*")])

vector = pickle.load(open("vectorizer.pkl", "rb"))
model = pickle.load(open("phishing.pkl", "rb"))


@app.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "ok", "message": "Phishing Detection API is running"})


@app.route("/predict", methods=["POST"])
def predict_api():
    data = request.get_json(silent=True) or {}
    url = data.get("url", "").strip()

    if not url:
        return jsonify({
            "error": "Please enter a website URL"
        }), 400

    try:
        cleaned_url = re.sub(r'^https?://(www\.)?', '', url)
        result = model.predict(vector.transform([cleaned_url]))[0]
        result = str(result).lower()

        if result == "bad":
            prediction = "phishing"
            message = "Potential Phishing Website"
        elif result == "good":
            prediction = "legitimate"
            message = "Legitimate Website"
        else:
            return jsonify({
                "error": "Unexpected model prediction",
                "model_output": result
            }), 500

        return jsonify({
            "prediction": prediction,
            "message": message
        })

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
