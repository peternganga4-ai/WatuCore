"""Statutory deduction schemes and configuration."""

from datetime import date, timedelta

from app.extensions import db
from app.models import StatutoryScheme
from app.models.payroll import PayrollComponent
from app.services import payroll_engine


def deduction_config(organisation_id: int, on_date: date | None = None) -> list[dict]:
    on_date = on_date or date.today()
    rows = []
    for code in ("PAYE", "NSSF", "SHA", "AHL"):
        scheme = payroll_engine.resolve_scheme(code, on_date, organisation_id)
        rows.append({
            "code": code,
            "label": (scheme.name if scheme else code),
            "basis": (scheme.notes or scheme.method) if scheme else "Not configured",
            "enabled": bool(scheme and scheme.is_active),
            "note": f"Version {scheme.version} · effective {scheme.effective_from.isoformat()}" if scheme else "No scheme configured",
            "version": scheme.version if scheme else None,
            "employeeRate": float(scheme.employee_rate) if scheme and scheme.employee_rate is not None else None,
            "employerRate": float(scheme.employer_rate) if scheme and scheme.employer_rate is not None else None,
            "illustrative": payroll_engine.is_illustrative_scheme(scheme),
        })
    components = db.session.query(PayrollComponent).filter_by(organisation_id=organisation_id).all()
    for comp in components:
        if comp.builtin_code:
            continue
        rows.append({
            "code": comp.code,
            "label": comp.name,
            "basis": {"fixed": "Fixed monthly amount",
                      "percent_gross": f"{float(comp.percent or 0) * 100:.2f}% of gross",
                      "percent_basic": f"{float(comp.percent or 0) * 100:.2f}% of basic"}.get(comp.calculation, comp.calculation),
            "enabled": comp.enabled,
            "note": "Configured by your organisation.",
            "illustrative": False,
        })
    return rows


def list_schemes(organisation_id: int) -> list[dict]:
    rows = (db.session.query(StatutoryScheme)
            .filter(db.or_(StatutoryScheme.organisation_id == organisation_id,
                           StatutoryScheme.organisation_id.is_(None)))
            .order_by(StatutoryScheme.code, StatutoryScheme.effective_from.desc()).all())
    return [r.to_dict() for r in rows]


def upsert_scheme(organisation_id: int, payload: dict, actor) -> dict:
    """Insert a new tenant-owned scheme version. History is never mutated."""
    record = StatutoryScheme(
        organisation_id=organisation_id,
        code=payload["code"],
        name=payload["name"],
        method=payload.get("method", "progressive"),
        employee_rate=payload.get("employee_rate"),
        employer_rate=payload.get("employer_rate"),
        effective_from=payload["effective_from"],
        rules=payload.get("rules") or {},
        notes=payload.get("notes"),
        source_reference=payload.get("source_reference"),
        is_active=payload.get("enabled", True),
    )
    # Retire the tenant's previous version of this code the day before the new one starts.
    previous = (db.session.query(StatutoryScheme)
                .filter(StatutoryScheme.organisation_id == organisation_id,
                        StatutoryScheme.code == payload["code"],
                        StatutoryScheme.effective_to.is_(None),
                        StatutoryScheme.effective_from < payload["effective_from"])
                .order_by(StatutoryScheme.effective_from.desc()).first())
    if previous:
        from datetime import timedelta

        previous.effective_to = payload["effective_from"] - timedelta(days=1)

    versions = [r.version for r in db.session.query(StatutoryScheme).filter(
        StatutoryScheme.organisation_id == organisation_id,
        StatutoryScheme.code == payload["code"]).all()]
    record.version = f"v{len(versions) + 1}"
    db.session.add(record)

    from app.services.audit_service import audit

    audit("payroll.scheme_updated", actor=actor, resource_type="statutory_scheme",
          resource_id=payload["code"],
          summary=f"{payload['code']} table {record.version} effective {payload['effective_from'].isoformat()}",
          organisation_id=organisation_id)
    db.session.commit()
    return record.to_dict()
