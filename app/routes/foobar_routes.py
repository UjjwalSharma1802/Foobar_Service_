from flask import Blueprint, jsonify, request
from app.services.foobar_service import FooBarService

foobar_bp = Blueprint("foobar", __name__)
foobar_service = FooBarService()


@foobar_bp.get("/health")
def health():
    return jsonify({"message": "Backend is running"}), 200


@foobar_bp.post("/foo")
def process_foo():
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Please send JSON data"}), 400

    foo = data.get("foo")

    if foo is None:
        return jsonify({"error": "foo is required"}), 400

    result = foobar_service.process_foo(foo)
    return jsonify(result), 200


@foobar_bp.post("/bar")
def process_bar():
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Please send JSON data"}), 400

    bar = data.get("bar")

    if bar is None:
        return jsonify({"error": "bar is required"}), 400

    result = foobar_service.process_bar(bar)
    return jsonify(result), 200
