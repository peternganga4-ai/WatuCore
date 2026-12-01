"""In-app notifications for the document workflow.

Messages name the category and the person only; document titles, filenames
and contents are never copied into notifications.
"""

from app.core.permissions import Permission
from app.services.notification_service import employee_users, notify_users, users_with

# My Documents (every tenant role) and the HR requests desk (document managers).
EMPLOYEE_LINK = "/app/documents"
REVIEW_LINK = "/app/requests"


def document_requested(request, employee, actor) -> int:
    category = request.category.name if request.category else "A"
    return notify_users(employee_users(request.organisation_id, employee.id),
                        request.organisation_id, "Document requested",
                        f"HR asked you to upload a {category.lower()} document.",
                        kind="document", link=EMPLOYEE_LINK, exclude_user_ids=(actor.id,))


def document_uploaded(document, employee, actor) -> int:
    category = document.category.name if document.category else "A"
    reviewers = users_with(document.organisation_id, Permission.DOCUMENT_MANAGE)
    return notify_users(reviewers, document.organisation_id, "Document awaiting review",
                        f"{employee.full_name} uploaded a {category.lower()} document.",
                        kind="document", link=REVIEW_LINK, exclude_user_ids=(actor.id,))


def document_reviewed(document, actor) -> int:
    category = document.category.name if document.category else "Your"
    outcome = "approved" if document.status == "Approved" else "returned for changes"
    return notify_users(employee_users(document.organisation_id, document.employee_id),
                        document.organisation_id, f"Document {outcome}",
                        f"Your {category.lower()} document was {outcome}.",
                        kind="document", link=EMPLOYEE_LINK, exclude_user_ids=(actor.id,))
