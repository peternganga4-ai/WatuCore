"""API blueprint registration."""


def register_routes(app):
    from app.routes.auth import bp as auth_bp
    from app.routes.attendance import bp as attendance_bp
    from app.routes.comms import bp as comms_bp
    from app.routes.employees import bp as employees_bp
    from app.routes.leave import bp as leave_bp
    from app.routes.payroll import bp as payroll_bp
    from app.routes.performance import bp as performance_bp
    from app.routes.recruitment import bp as recruitment_bp
    from app.routes.admin import bp as admin_bp
    from app.routes.dashboard import bp as dashboard_bp
    from app.routes.documents import bp as documents_bp
    from app.routes.reports import bp as reports_bp
    from app.routes.platform import bp as platform_bp
    from app.routes.settings import bp as settings_bp
    from app.routes.user_links import bp as user_links_bp
    from app.routes.audit_details import bp as audit_details_bp

    prefix = app.config.get("API_PREFIX", "/api/v1")
    for blueprint in (auth_bp, attendance_bp, comms_bp, employees_bp, leave_bp,
                      payroll_bp, performance_bp, recruitment_bp, admin_bp,
                      dashboard_bp, reports_bp, platform_bp, settings_bp, user_links_bp,
                      documents_bp, audit_details_bp):
        app.register_blueprint(blueprint, url_prefix=prefix + blueprint.url_prefix)
