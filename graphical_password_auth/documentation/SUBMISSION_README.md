# Graphical Password Authentication System with Secure Click-Point Verification and Login Activity Monitoring

Final submission package (GraphiPass). An educational implementation – not certified production authentication software.

| Folder | Contents |
|---|---|
| `source_code/` | Complete Django project (`README.md` inside explains installation and demo data) |
| `database/` | Database instructions and `schema.sql` (empty schema from the migrations) |
| `static_assets/` | CSS, JavaScript, icons and local Bootstrap / Chart.js libraries |
| `sample_images/` | The 12 authentication images and their attribution (`ATTRIBUTION.md`) |
| `documentation/` | Abstract, project report (DOCX + Markdown), SRS, data dictionary, testing report, user manual, administrator manual, references, UML document, screenshots, real test results |
| `diagrams/` | Mermaid sources and rendered PNGs: `architecture/`, `dfd/`, `uml/`, `er/` |
| `presentations/` | `review_presentation.pptx`, `final_viva.pptx` |
| `viva/` | `viva_questions.docx` (80 questions), `demonstration_script.docx` |

## Quick start

```
cd source_code
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate   (macOS/Linux)
pip install -r requirements.txt
python manage.py generate_encryption_key --write
python manage.py migrate
python manage.py seed_demo --with-activity
python manage.py runserver
```

Open http://127.0.0.1:8000/ . Development demo accounts are listed in `source_code/README.md` only.

## Tests

```
python manage.py test                 # all tests (Selenium tests need Google Chrome)
python scripts/run_tests_report.py    # tests + report in documentation/testing/
```
