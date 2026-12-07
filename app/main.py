"""A tiny web API. Small enough to understand, real enough to deploy."""

import os

from flask import Flask, jsonify, request

from app import calculator

APP_VERSION = os.getenv("APP_VERSION", "dev")

OPERATIONS = {
    "add": calculator.add,
    "subtract": calculator.subtract,
    "multiply": calculator.multiply,
    "divide": calculator.divide,
}


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        return jsonify(message="Hello from the CI/CD learning project!", version=APP_VERSION)

    @app.get("/health")
    def health():
        # Deployment platforms and smoke tests call this to check the app is alive.
        return jsonify(status="ok")

    @app.get("/calc/<operation>")
    def calc(operation: str):
        if operation not in OPERATIONS:
            return jsonify(error=f"Unknown operation '{operation}'"), 404
        try:
            a = float(request.args["a"])
            b = float(request.args["b"])
        except (KeyError, ValueError):
            return jsonify(error="Query params 'a' and 'b' must be numbers"), 400
        try:
            result = OPERATIONS[operation](a, b)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        return jsonify(operation=operation, a=a, b=b, result=result)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
