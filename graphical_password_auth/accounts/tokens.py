"""
Secure, expiring tokens for e-mail links.

Both generators reuse Django's PasswordResetTokenGenerator, which signs the
token with SECRET_KEY (HMAC) and rejects it after PASSWORD_RESET_TIMEOUT
seconds. We only change *what* is hashed into the token, so that a token stops
working as soon as the thing it was issued for has happened.
"""

from django.contrib.auth.tokens import PasswordResetTokenGenerator


class RecoveryTokenGenerator(PasswordResetTokenGenerator):
    """
    Token for account recovery.

    The hash includes the current graphical-credential version. After the user
    enrolls a new graphical password the version changes, so the link in the
    e-mail can no longer be used (single use).
    """

    key_salt = "graphipass.accounts.RecoveryTokenGenerator"

    def _make_hash_value(self, user, timestamp):
        credential = getattr(user, "graphical_credential", None)
        version = credential.credential_version if credential else 0
        return f"{user.pk}{user.password}{version}{user.is_active}{timestamp}"


class EmailVerificationTokenGenerator(PasswordResetTokenGenerator):
    """Token for confirming an e-mail address; invalid once verified."""

    key_salt = "graphipass.accounts.EmailVerificationTokenGenerator"

    def _make_hash_value(self, user, timestamp):
        return f"{user.pk}{user.email}{user.email_verified}{timestamp}"


recovery_token_generator = RecoveryTokenGenerator()
email_verification_token_generator = EmailVerificationTokenGenerator()
