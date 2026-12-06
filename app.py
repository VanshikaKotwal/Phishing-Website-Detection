from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import pickle
import re

app = Flask(__name__)
CORS(app)

vector = pickle.load(open("vectorizer.pkl", 'rb'))
model = pickle.load(open("phishing.pkl", 'rb'))


@app.route("/", methods=['GET', 'POST'])
def index():
    if request.method == "POST":
        url = request.form['url']

        cleaned_url = re.sub(r'^https?://(www\.)?', '', url)

        predict = model.predict(vector.transform([cleaned_url]))[0]

        if predict == "bad":
            predict = "This is a Phishing website !!"
        elif predict == "good":
            predict = "This is healthy and good website !!"
        else:
            predict = "Something went wrong !!"

        return render_template("index.html", predict=predict)

    else:
        return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict_api():

    # Receive JSON from frontend
    data = request.get_json(silent=True) or {}
    url = data.get("url", "").strip()

    if not url:
        return jsonify({
            "error": "Please enter a website URL"
        }), 400

    try:
        # Apply the same preprocessing used in your existing backend
        cleaned_url = re.sub(
            r'^https?://(www\.)?', '', url
        )

        # Predict using your existing ML model
        result = model.predict(
            vector.transform([cleaned_url])
        )[0]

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
    app.run(debug=True)