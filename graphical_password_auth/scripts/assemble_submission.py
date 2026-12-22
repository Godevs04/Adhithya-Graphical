"""
Assemble the FINAL_SUBMISSION folder next to the project folder.

    python scripts/assemble_submission.py

Secrets (.env), the virtual environment, caches, the development database and
test artefacts are never copied. The database folder contains an empty,
migrated schema plus instructions instead of the demo database.
"""

import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TARGET = PROJECT.parent / "FINAL_SUBMISSION"
DOCS = PROJECT / "documentation"

EXCLUDE = (
    ".env",
    ".venv",
    "venv",
    "__pycache__",
    "*.pyc",
    "db.sqlite3",
    "test_db.sqlite3*",
    "staticfiles",
    "media",
    ".DS_Store",
    ".git",
    "node_modules",
    "*.log",
)

DOCX = {
    "abstract": "abstract.docx",
    "project_report": "project_report.docx",
    "srs": "srs.docx",
    "data_dictionary": "data_dictionary.docx",
    "testing_report": "testing_report.docx",
    "user_manual": "user_manual.docx",
    "admin_manual": "admin_manual.docx",
    "references": "references.docx",
    "uml_and_diagrams": "uml_and_diagrams.docx",
}


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def build_empty_schema(dest):
    """Create database/schema.sql from the migrations using a throwaway database."""
    tmp_db = dest / "empty_schema.sqlite3"
    env_cmd = [sys.executable, "manage.py", "migrate", "--noinput"]
    env = dict(os.environ, SQLITE_DB_NAME=str(tmp_db))
    result = subprocess.run(env_cmd, cwd=PROJECT, env=env, capture_output=True, text=True)
    if result.returncode or not tmp_db.exists():
        return False
    with sqlite3.connect(tmp_db) as conn:
        (dest / "schema.sql").write_text("\n".join(conn.iterdump()) + "\n")
    return True


def main():
    if TARGET.exists():
        shutil.rmtree(TARGET)
    TARGET.mkdir()

    # A. Source code (without secrets / local artefacts / generated docs).
    shutil.copytree(PROJECT, TARGET / "source_code", ignore=shutil.ignore_patterns(*EXCLUDE, "documentation"))
    shutil.copytree(DOCS / "markdown", TARGET / "source_code" / "documentation" / "markdown")
    shutil.copytree(DOCS / "diagrams", TARGET / "source_code" / "documentation" / "diagrams")

    # Static assets and sample images.
    shutil.copytree(PROJECT / "static", TARGET / "static_assets", ignore=shutil.ignore_patterns(*EXCLUDE))
    shutil.copytree(PROJECT / "sample_images", TARGET / "sample_images")

    # Database: schema + instructions (the demo database is regenerated, not shipped).
    db_dir = TARGET / "database"
    db_dir.mkdir()
    schema_ok = build_empty_schema(db_dir)
    (db_dir / "README.md").write_text(
        "# Database\n\nThe application uses SQLite. The database file `db.sqlite3` is created by Django:\n\n"
        "```\npython manage.py migrate\npython manage.py seed_demo --with-activity   # optional demo data\n```\n\n"
        + (
            "`schema.sql` is an SQL dump of the empty schema produced by the migrations (for reference).\n"
            if schema_ok
            else ""
        )
        + "See `documentation/data_dictionary.docx` for every table and field.\n"
    )

    # Documentation.
    doc_dir = TARGET / "documentation"
    for stem, name in DOCX.items():
        src = DOCS / "docx" / f"{stem}.docx"
        if src.exists():
            copy(src, doc_dir / name)
    copy(DOCS / "markdown" / "02_project_report.md", doc_dir / "project_report.md")
    shutil.copytree(DOCS / "screenshots", doc_dir / "screenshots")
    shutil.copytree(DOCS / "testing", doc_dir / "test_results")

    # Diagrams (sources + rendered PNGs) grouped as requested.
    shutil.copytree(DOCS / "diagrams", TARGET / "diagrams")

    # Presentations and viva material.
    for name in ("review_presentation.pptx", "final_viva.pptx"):
        copy(DOCS / "presentations" / name, TARGET / "presentations" / name)
    copy(DOCS / "docx" / "viva_questions.docx", TARGET / "viva" / "viva_questions.docx")
    copy(DOCS / "docx" / "demonstration_script.docx", TARGET / "viva" / "demonstration_script.docx")

    copy(PROJECT / "documentation" / "SUBMISSION_README.md", TARGET / "README.md")

    leaked = [p for p in TARGET.rglob("*") if p.name == ".env" or p.suffix == ".sqlite3"]
    for p in leaked:
        if p.name != "empty_schema.sqlite3":
            sys.exit(f"Refusing: sensitive file copied: {p}")
    (db_dir / "empty_schema.sqlite3").unlink(missing_ok=True)
    files = sum(1 for p in TARGET.rglob("*") if p.is_file())
    print(f"FINAL_SUBMISSION assembled at {TARGET} ({files} files)")


if __name__ == "__main__":
    main()
