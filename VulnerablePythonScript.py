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

# Credentials are never hard-coded in source. They are injected at runtime
# from the environment / secret store:
#   ADMIN_USERNAME       - the admin username
#   ADMIN_PASSWORD_HASH  - "<salt_hex>$<sha256_hex>" where
#                          sha256_hex = sha256(salt_bytes + password).hexdigest()
# If they are not provided, authentication fails closed (every login is rejected).
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', '')
ADMIN_PASSWORD_HASH = os.environ.get('ADMIN_PASSWORD_HASH', '')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    salt_hex, _, digest_hex = ADMIN_PASSWORD_HASH.partition('$')
    try:
        salt = bytes.fromhex(salt_hex)
    except ValueError:
        salt = b''
    candidate = hashlib.sha256(salt + password.encode('utf-8')).hexdigest()
    if (ADMIN_USERNAME and ADMIN_PASSWORD_HASH
            and hmac.compare_digest(username, ADMIN_USERNAME)
            and hmac.compare_digest(candidate, digest_hex)):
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
