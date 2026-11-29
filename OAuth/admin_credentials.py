"""Password and short-lived second-factor challenges for OAuth administration."""
import hashlib
import secrets

from django.contrib.auth.hashers import check_password, is_password_usable, make_password
from django.core import signing


def has_password(account):
    return bool(account.password_hash and is_password_usable(account.password_hash))


def valid_new_password(value):
    return isinstance(value, str) and 12 <= len(value) <= 256 and bool(value.strip())


def verify_password(account, value):
    return (
        isinstance(value, str) and 0 < len(value) <= 256
        and has_password(account) and check_password(value, account.password_hash)
    )


def set_password(account, value):
    account.password_hash = make_password(value)
    account.login_challenge_hash = ""


def _salt(account):
    return "oauth-admin.password-challenge:" + account._meta.label_lower


def _digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def issue_challenge(account):
    token = signing.dumps((str(account.pk), secrets.token_urlsafe(32)), salt=_salt(account))
    account.login_challenge_hash = _digest(token)
    account.save(update_fields=["login_challenge_hash"])
    return token


def verify_challenge(account, value):
    if not isinstance(value, str) or len(value) > 512 or not account.login_challenge_hash:
        return False
    if not secrets.compare_digest(account.login_challenge_hash, _digest(value)):
        return False
    try:
        account_id, _nonce = signing.loads(value, salt=_salt(account), max_age=300)
    except signing.BadSignature:
        return False
    return account_id == str(account.pk)
