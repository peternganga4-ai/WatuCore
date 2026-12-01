"""Shared helpers for notification tests (throwaway in-memory database only)."""

from app.extensions import db
from app.models import Notification, NotificationPreference, User
from tests.helpers import add_user, tenant, token_for


def user_of(app, email: str) -> User:
    with app.app_context():
        user = db.session.query(User).filter_by(email=email).one()
        db.session.expunge(user)
        return user


def uid(app, role: str) -> int:
    """User id of a `leave_company` login, e.g. uid(app, "hr_manager")."""
    return user_of(app, f"{role}@leave.test").id


def inbox(app, user_id: int) -> list[Notification]:
    with app.app_context():
        rows = (db.session.query(Notification).filter_by(user_id=user_id)
                .order_by(Notification.id).all())
        db.session.expunge_all()
        return rows


def recipients(app, kind: str | None = None) -> set[int]:
    """User ids holding at least one notification (optionally of one kind)."""
    with app.app_context():
        query = db.session.query(Notification.user_id)
        if kind:
            query = query.filter(Notification.kind == kind)
        return {row[0] for row in query.distinct()}


def set_in_app(app, user_id: int, *, enabled=True, **categories):
    """Store a preference row as the settings page would (channels.inApp.<category>)."""
    with app.app_context():
        user = db.session.get(User, user_id)
        db.session.add(NotificationPreference(
            organisation_id=user.organisation_id, user_id=user_id, in_app_enabled=enabled,
            categories={"inApp": categories}))
        db.session.commit()


def tenant_b_login(app, role="hr_manager") -> tuple[int, str]:
    """A login in tenant B, to prove nothing crosses tenants."""
    with app.app_context():
        user = add_user(tenant("tenant-b"), f"{role}@tenant-b.test", role)
        db.session.commit()
        return user.id, token_for(user)
