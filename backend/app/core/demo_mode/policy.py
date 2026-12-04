"""Demo Mode write policy: the only state-changing requests the public demo accepts.

Default deny. A write whose (HTTP method, Flask endpoint) pair is not listed here is
refused, including any route added later. Endpoints are resolved by the router, so
other spellings of a URL cannot reach a different rule. Every allowed route still
runs its normal authentication, permission and tenant checks, and the demo data is
restored by the scheduled reset.

Deliberately absent (blocked): registration, activation and email verification;
password and profile changes; user administration, invitations and account links;
organisation, system and platform settings; employee records, photos and departments;
leave types and payroll schemes; documents and uploads; announcement authoring,
moderation and comments; recruitment; performance cycles and goal deletion.
"""

SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})

ALLOWED_WRITES = frozenset({
    # Session: without these no visitor can sign in, stay signed in or sign out.
    ("POST", "auth.login"),
    ("POST", "auth.refresh"),
    ("POST", "auth.logout"),
    # Attendance: clocking and the correction workflow.
    ("POST", "attendance.clock_in"),
    ("POST", "attendance.clock_out"),
    ("POST", "attendance.submit_correction"),
    ("POST", "attendance.cancel_correction"),
    ("POST", "attendance.decide_correction"),
    ("POST", "attendance.manual"),
    # Leave: apply, approve or reject, cancel (DELETE cancels; it does not erase).
    ("POST", "leave.apply_leave"),
    ("PATCH", "leave.decide"),
    ("DELETE", "leave.cancel"),
    # Payroll: run lifecycle with the existing calculation engine.
    ("POST", "payroll.create_run"),
    ("PATCH", "payroll.change_status"),
    ("POST", "payroll.approve"),
    ("POST", "payroll.mark_paid"),
    # Performance: goals and reviews (cycles are seeded, not created by visitors).
    ("POST", "performance.create_goal"),
    ("PATCH", "performance.update_goal"),
    ("POST", "employees.create_employee_goal"),
    ("POST", "performance.create_review"),
    ("PATCH", "performance.submit_review"),
    # Engagement without free text: acknowledge, react, mark as read.
    ("POST", "comms.announcement_acknowledge"),
    ("PUT", "comms.announcement_set_reaction"),
    ("POST", "comms.announcement_mark_read"),
    # The caller's own notifications.
    ("PATCH", "comms.mark_read"),
    ("POST", "comms.read_all"),
    ("POST", "comms.clear"),
    ("DELETE", "comms.delete_notification"),
    ("PATCH", "comms.update_preferences"),
})
