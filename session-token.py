# Session Token Microservice - A Flask service for creating and validating session tokens.

from flask import Flask, request, jsonify
import uuid
import time

app = Flask(__name__)

# tokens stores every active token as a key, with its expiration timestamp as the value.
# When a token is created it is added here; when it expires or is validated as expired
# it is removed so the dictionary does not grow forever.
tokens = {}

# TOKEN_LIFETIME is how many seconds a token stays valid after creation.
# 900 seconds equals 15 minutes.
TOKEN_LIFETIME = 900


# create_token: Generates a new UUID-based session token, stores it with an expiration time, and returns it.
# Prerequisites: None.
# Arguments: None (reads nothing from the request body).
# Returns: JSON with "status" ("ok"), "token" (str), and "expires_in" (int seconds).
@app.route("/create", methods=["POST"])
def create_token():
    # uuid4 produces a random UUID so every token is unique.
    token = str(uuid.uuid4())

    # Store the token with its expiration timestamp (current time plus lifetime).
    tokens[token] = time.time() + TOKEN_LIFETIME

    # Return the token and how many seconds until it expires.
    return jsonify({"status": "ok", "token": token, "expires_in": TOKEN_LIFETIME})


# validate_token: Checks whether a token exists and has not expired.
# Prerequisites: None.
# Arguments: JSON body with "token" (str).
# Returns: JSON with "status" set to "ok", "expired", or "invalid".
@app.route("/validate", methods=["POST"])
def validate_token():
    # Try to parse the JSON body. If parsing fails or body is missing, default to
    # an empty dictionary so the rest of the function still runs without crashing.
    data = request.get_json(silent=True) or {}
    token = data.get("token", "")

    # If the token is not in the dictionary at all, it was never issued or was
    # already cleaned up after expiring.
    if token not in tokens:
        return jsonify({"status": "invalid"})

    # If the current time is past the stored expiration, the token has expired.
    # Remove it from the dictionary so it cannot be checked again.
    if time.time() > tokens[token]:
        del tokens[token]
        return jsonify({"status": "expired"})

    # Token exists and has not expired, so it is still valid.
    return jsonify({"status": "ok"})


# Start the Flask development server on port 5003 when this file is run directly.
if __name__ == "__main__":
    app.run(port=5003)
