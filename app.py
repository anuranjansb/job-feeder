import os
from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load()


@app.get("/jobs")
def get_jobs():
    city = request.args.get("city")
    q = request.args.get("q")
    fresher_param = request.args.get("fresher_only", "true").lower()
    fresher_only = fresher_param not in ("0", "false", "no")

    matches = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return jsonify(matches)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)