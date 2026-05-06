from passlib.context import CryptContext
import pyotp

# Password hashing configuration using bcrypt
password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    # Hash plain password before storing in DB
    return password_context.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    # Compare plain password with stored hash
    return password_context.verify(password, hashed_password)


def password_is_strong(password: str) -> bool:
    # Enforce bcrypt-safe password policy
    if len(password) < 10:
        return False
    if len(password.encode("utf-8")) > 72:
        return False
    if not any(char.isupper() for char in password):
        return False
    if not any(char.islower() for char in password):
        return False
    if not any(char.isdigit() for char in password):
        return False
    if not any(not char.isalnum() for char in password):
        return False
    return True


def generate_2fa_secret() -> str:
    # Generate unique secret for TOTP (Google Authenticator etc.)
    return pyotp.random_base32()


def get_2fa_uri(email: str, secret: str) -> str:
    # Create QR-compatible URI for authenticator apps
    return pyotp.TOTP(secret).provisioning_uri(
        name=email,
        issuer_name="FaunaSense"
    )


def verify_2fa_code(secret: str, code: str) -> bool:
    # Validate user-entered 2FA code
    return pyotp.TOTP(secret).verify(code, valid_window=1)