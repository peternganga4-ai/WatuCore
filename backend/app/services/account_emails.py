"""Account-related emails that keep sign-up from revealing registered addresses."""

from flask import current_app

from app.services.mailer import send_email

SIGNUP_REPLY_MESSAGE = ("Check your email to continue. If this address can be used for a new "
                        "workspace, we have sent a link to verify it.")


def signup_reply(email: str, verification_token: str | None = None) -> dict:
    """The one response body for every sign-up, new or already-registered email.

    Identical fields and message either way, so the reply never reveals whether
    an account exists. The verification token is added only in development and
    tests (never in production) so local sign-up can be completed without SMTP.
    """
    reply = {"status": "pending_email_verification", "email": email,
             "message": SIGNUP_REPLY_MESSAGE}
    if verification_token and (current_app.debug or current_app.testing):
        reply["verificationToken"] = verification_token
    return reply


def send_existing_account_notice(user) -> None:
    """Tell the real owner that someone tried to sign up with their address."""
    login_url = f"{current_app.config['FRONTEND_URL'].rstrip('/')}/login"
    body = (
        f"Hello {user.name},\n\n"
        "Someone, possibly you, tried to create a new Watucore workspace with this email "
        "address. You already have a Watucore account, so no new workspace was created.\n\n"
        f"Sign in here: {login_url}\n"
        "If you have forgotten your password, ask your company administrator to reset it.\n\n"
        "If this was not you, no action is needed; your account has not been changed."
    )
    send_email(user.email, "You already have a Watucore account", body)
