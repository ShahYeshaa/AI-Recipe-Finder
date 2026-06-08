import secrets

# Generates a 32-byte (256-bit) cryptographically secure secret key in hex format
secret_key = secrets.token_hex(32)

print(secret_key)