import ipaddress
import os
import subprocess
import requests
from flask import Flask, request

app = Flask(__name__)

def is_public_ip(value):
    """Return True only for valid, publicly routable IP address literals.

    Rejects anything that is not a parseable IP address, and any address
    that is loopback, private, link-local, multicast, reserved, or
    unspecified, so the /ping endpoint cannot be used to probe internal
    or otherwise non-public networks (SSRF).
    """
    try:
        addr = ipaddress.ip_address(value)
    except ValueError:
        return False
    return not (addr.is_private
                or addr.is_loopback
                or addr.is_link_local
                or addr.is_multicast
                or addr.is_reserved
                or addr.is_unspecified)

@app.route('/ping', methods=['GET'])
def ping():
    ip = request.args.get('ip', '')
    if not is_public_ip(ip):
        return "Invalid or non-public IP address", 400
    result = subprocess.check_output(['ping', '-c', '4', ip])
    return result

USERNAME = 'admin'
PASSWORD = 'password123'

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    if username == USERNAME and password == PASSWORD:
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
