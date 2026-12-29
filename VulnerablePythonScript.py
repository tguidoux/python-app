import hashlib
import hmac
import os
import subprocess
import requests
from flask import Flask, request

app = Flask(__name__)

@app.route('/ping', methods=['GET'])
def ping():
    ip = request.args.get('ip', '')
    result = subprocess.check_output(['ping', '-c', '4', ip])
    return result

# Credentials are configured per-deployment via environment variables; no
# credential values are stored in source code. ADMIN_PASSWORD_HASH holds a
# salted PBKDF2-HMAC-SHA256 hash (format: iterations$salt_hex$hash_hex) of the
# admin password, so the plaintext password never appears in the repository.
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD_HASH = os.environ.get('ADMIN_PASSWORD_HASH', '')


def _hash_password(password, salt, iterations):
    return hashlib.pbkdf2_hmac(
        'sha256', password.encode('utf-8'), bytes.fromhex(salt), iterations
    ).hex()


def _verify_password(password, stored_hash):
    """Constant-time check of a plaintext password against a stored PBKDF2 hash."""
    try:
        iterations_hex, salt_hex, hash_hex = stored_hash.split('$')
        iterations = int(iterations_hex)
        if iterations <= 0 or not salt_hex or not hash_hex:
            return False
        candidate = _hash_password(password, salt_hex, iterations)
    except (ValueError, AttributeError, TypeError):
        # Malformed stored hash: fail closed rather than raising.
        return False
    return hmac.compare_digest(candidate, hash_hex)


@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    # No password hash configured: authentication is disabled, fail closed.
    if not ADMIN_PASSWORD_HASH:
        return "Login failed", 401
    if username == ADMIN_USERNAME and _verify_password(password, ADMIN_PASSWORD_HASH):
        return "Login successful"
    else:
        return "Login failed", 401

@app.route('/unserialize', methods=['POST'])
def unserialize():
    import pickle
    data = request.data
    obj = pickle.loads(data)
    return str(obj)

@app.route('/requests_example', methods=['GET'])
def requests_example():
    response = requests.get('https://example.com')
    return response.content

@app.route('/user', methods=['GET'])
def get_user():
    user_id = request.args.get('id', '')
    query = "SELECT * FROM users WHERE id = '" + user_id + "'"
    result = run_query(query)  # This function is not defined but simulates a database query
    return str(result)

def run_query(query):
    # Simulating a database query without proper sanitization (SQL Injection risk)
    return "Query result for: " + query

if __name__ == '__main__':
    app.run(debug=True)
