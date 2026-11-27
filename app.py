import os

from flask import Flask, jsonify, render_template, request

from calculator import CalculatorError, calculate


def create_app():
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/calculate")
    def api_calculate():
        data = request.get_json(silent=True)
        expression = data.get("expression", "") if isinstance(data, dict) else ""
        try:
            return jsonify(result=calculate(expression))
        except CalculatorError as exc:
            return jsonify(error=str(exc)), 400

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
