from flask import Blueprint, Response, jsonify
from flask_jwt_extended import jwt_required

from app.core.permissions import Permission
from app.routes.common import param, require
from app.services import auth_service, report_service

bp = Blueprint("reports", __name__, url_prefix="/reports")


@bp.get("")
@bp.get("/<key>")
@jwt_required()
def build_report(key=None):
    principal = auth_service.current_principal()
    require(principal, Permission.REPORTS_VIEW)
    if not key:
        return jsonify(report_service.available_reports(principal))
    filters = {name: value for name, value in request_args().items()}
    report = report_service.build(principal, key, filters)
    if param("format") == "csv":
        filename, content = report_service.to_csv(report)
        return Response(content, mimetype="text/csv", headers={"Content-Disposition": f'attachment; filename="{filename}"'})
    return jsonify(report)


def request_args():
    from flask import request
    return request.args
