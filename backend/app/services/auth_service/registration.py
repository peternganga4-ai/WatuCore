"""Public company sign-up (neutral replies; see account_emails)."""

from app.extensions import bcrypt, db
from app.models import Organisation, User
from app.models.organisation import default_settings
from app.services.account_emails import send_existing_account_notice, signup_reply
from app.services.security_events import record_security_event
from app.utils.slugify import unique_slug
from .account_email import send_account_email
from .tokens import create_account_token


def register_company(payload: dict) -> dict:
    """Public self-signup: creates the tenant, its first admin, and default
    leave types / statutory schemes so the workspace is usable immediately.

    The account lands in `pending_verification` — platform activation is a
    separate step performed by a super admin.
    """
    email = payload["email"].strip().lower()
    existing = db.session.query(User).filter(db.func.lower(User.email) == email).one_or_none()
    if existing is not None:
        # Never reveal that the address is registered: create nothing, tell the
        # real owner by email, and answer exactly like a new sign-up. Hashing the
        # password anyway keeps the bcrypt cost (most of the response time) the same.
        bcrypt.generate_password_hash(payload["password"])
        send_existing_account_notice(existing)
        record_security_event("auth.signup_existing_email", existing,
                              "Sign-up attempted with this account's email address")
        db.session.commit()
        return signup_reply(email)

    name = (payload.get("name") or f"{payload.get('first_name','')} {payload.get('last_name','')}").strip()
    company_name = payload["company_name"].strip()

    org = Organisation(
        name=company_name,
        slug=unique_slug(company_name, Organisation),
        industry=payload.get("industry"),
        address=payload.get("address"),
        phone=payload.get("phone"),
        email=email,
        website=payload.get("website"),
        plan="Trial",
        status="Trial",
        seats=25,
        settings=default_settings(),
    )
    db.session.add(org)
    db.session.flush()

    user = User(
        organisation_id=org.id,
        name=name,
        email=email,
        role="company_admin",
        title=payload.get("job_title") or "Company Administrator",
        status="Pending Verification",
        is_active=False,
        email_verified=False,
        must_change_password=False,
    )
    user.set_password(payload["password"])
    db.session.add(user)
    db.session.flush()

    # Seed the tenant's defaults with the SAME code used by `flask seed-defaults`
    # so a new workspace behaves identically to the demo one.
    from app.services.bootstrap_service import seed_org_defaults

    seed_org_defaults(org)

    from app.services.audit_service import audit

    raw_token = create_account_token(user)
    send_account_email(user.email, raw_token, user.name)

    audit("organisation.registered", actor=user, resource_type="organisation", resource_id=org.id,
          summary=f"{company_name} registered", organisation_id=org.id)
    db.session.commit()

    return signup_reply(email, raw_token)
