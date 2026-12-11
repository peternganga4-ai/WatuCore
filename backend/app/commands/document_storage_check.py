"""`flask check-document-storage`: compare document records with stored files. Read-only.

Reports counts, the ids of documents whose file is missing, and the random storage keys
of files no record points to. It never shows names, filenames or contents, and never
deletes, moves, repairs or writes anything: the database transaction is read-only and
always rolled back. Exit status: 0 consistent, 1 problems found, 2 storage unreadable.
"""

import click
from sqlalchemy import text

from app.core.errors import StorageUnavailableError
from app.extensions import db
from app.models import Employee, EmployeeDocument
from app.services.document_storage import get_storage


def storage_report(storage) -> dict:
    """Raises OSError when the storage folder cannot be read."""
    db.session.rollback()  # a fresh transaction, so it can be made read-only first
    if db.engine.dialect.name == "postgresql":
        db.session.execute(text("SET TRANSACTION READ ONLY"))
    try:
        documents = db.session.query(EmployeeDocument.id, EmployeeDocument.storage_key).order_by(
            EmployeeDocument.id).all()
        photos = {key for (key,) in db.session.query(Employee.photo_storage_key).filter(
            Employee.photo_storage_key.isnot(None))}
    finally:
        db.session.rollback()
    stored = storage.stored_keys()
    missing = [document_id for document_id, key in documents if key not in stored]
    known = {key for _, key in documents} | photos
    return {"records": len(documents), "stored": len(documents) - len(missing),
            "missing": missing, "orphans": sorted(stored - known),
            "photos_missing": len(photos - stored)}


def _echo_report(report: dict) -> None:
    click.echo(f"Document records: {report['records']}")
    click.echo(f"Records with their stored file: {report['stored']}")
    click.echo(f"Records whose file is missing: {len(report['missing'])}")
    if report["missing"]:
        click.echo("  Document ids: " + ", ".join(str(i) for i in report["missing"]))
    click.echo(f"Stored files with no record: {len(report['orphans'])}")
    for key in report["orphans"]:
        click.echo(f"  Storage key: {key}")
    click.echo(f"Profile photos whose file is missing: {report['photos_missing']}")


def register_document_commands(app) -> None:
    @app.cli.command("check-document-storage")
    def check_document_storage_command():
        """Report document records without files and files without records (read-only)."""
        try:
            report = storage_report(get_storage())
        except (OSError, StorageUnavailableError) as error:
            reason = getattr(error, "strerror", None) or type(error).__name__
            click.echo(f"Document storage could not be read ({reason}). Check that "
                       "DOCUMENT_STORAGE_PATH points to a readable folder.", err=True)
            raise click.exceptions.Exit(2)
        _echo_report(report)
        problems = report["missing"] or report["orphans"] or report["photos_missing"]
        raise click.exceptions.Exit(1 if problems else 0)
