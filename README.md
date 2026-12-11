# python-app
This repository contains a Python web application designed for testing purposes.

## Configuration

The `/login` endpoint never stores credentials in source. Provide them at
runtime via the environment (or your secret manager):

- `ADMIN_USERNAME` — the admin username
- `ADMIN_PASSWORD_HASH` — `"<salt_hex>$<sha256_hex>"`, where
  `sha256_hex = sha256(salt_bytes + password).hexdigest()`

Example:

    salt=$(python3 -c "import os; print(os.urandom(16).hex())")
    hash=$(python3 -c "import hashlib,os; print(hashlib.sha256(bytes.fromhex('$salt') + b'secret-password').hexdigest())")
    export ADMIN_USERNAME=admin
    export ADMIN_PASSWORD_HASH="$salt$$hash"

If these variables are unset, all login attempts are rejected (fail closed).
