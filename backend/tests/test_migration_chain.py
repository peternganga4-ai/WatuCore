"""The migration history is one linear chain with a frozen baseline.

Applying the chain itself is verified against a PostgreSQL *_test* database
(upgrade, `flask db check`, downgrade to the baseline, upgrade again); this
test guards the structure without needing a database.
"""

from pathlib import Path

from alembic.script import ScriptDirectory

VERSIONS = Path(__file__).resolve().parent.parent / "migrations" / "versions"


def _scripts():
    return ScriptDirectory(str(VERSIONS.parent), version_locations=[str(VERSIONS)])


def test_history_is_linear_with_a_single_head_and_base():
    scripts = _scripts()
    assert len(scripts.get_heads()) == 1 and len(scripts.get_bases()) == 1
    for revision in scripts.walk_revisions():
        assert not revision.is_merge_point and not revision.is_branch_point


def test_existing_databases_stamped_at_the_old_id_have_the_whole_baseline():
    scripts = _scripts()
    baseline = [rev.revision for rev in scripts.iterate_revisions("0001_initial_schema", "base")]
    assert baseline[0] == "0001_initial_schema" and len(baseline) == 20
    assert all(rev.startswith("0001_") for rev in baseline)


def test_no_migration_builds_tables_from_the_live_models():
    # create_all() on live models was the old baseline's defect.
    for path in VERSIONS.glob("*.py"):
        text = path.read_text()
        assert "metadata.create_all" not in text, path.name
        assert "import app.models" not in text, path.name


def test_new_revisions_can_be_downgraded():
    for path in sorted(VERSIONS.glob("000[2-9]_*.py")):
        downgrade = path.read_text().split("def downgrade():", 1)[1]
        assert "op.drop_" in downgrade and "RuntimeError" not in downgrade, path.name
