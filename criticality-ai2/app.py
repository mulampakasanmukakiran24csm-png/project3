"""Flask entry point for Criticality AI."""

import logging

from flask import Flask, jsonify, render_template, request

from backend import config
from backend.ratelimit import RateLimiter
from backend.services.risk_analyzer import analyze_scenario

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


def create_app() -> Flask:
    """Application factory (a fresh app and rate limiter per call, which eases testing)."""
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_REQUEST_BYTES
    limiter = RateLimiter(config.RATE_LIMIT_REQUESTS, config.RATE_LIMIT_WINDOW_SECONDS)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.after_request
    def set_security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            min_len=config.MIN_SCENARIO_LENGTH,
            max_len=config.MAX_SCENARIO_LENGTH,
        )

    @app.post("/api/assess")
    def assess():
        # Never log scenario text: it may contain sensitive user data.
        if not limiter.allow(request.remote_addr or "unknown"):
            return jsonify(error="Too many requests. Please wait a minute."), 429

        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="Request body must be a JSON object."), 400

        try:
            result = analyze_scenario(payload.get("task"), payload.get("scenario"))
        except ValueError as exc:
            return jsonify(error=str(exc)), 400
        except RuntimeError as exc:
            logger.error("Assessment failed: %s", exc)
            return jsonify(error=str(exc)), 502
        return jsonify(result=result)

    @app.errorhandler(413)
    def too_large(_exc):
        return jsonify(error="Request is too large."), 413

    @app.errorhandler(404)
    def not_found(_exc):
        return jsonify(error="Not found."), 404

    @app.errorhandler(500)
    def server_error(_exc):
        return jsonify(error="Internal server error."), 500

    return app


app = create_app()

if __name__ == "__main__":
    # debug=False: the Werkzeug debugger allows remote code execution if exposed.
    app.run(host="127.0.0.1", port=5000, debug=False)
