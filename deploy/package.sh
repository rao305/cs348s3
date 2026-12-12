#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PYTHON'
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

files = [
    "main.py", "database.py", "setup_database.py", "migrate_stage3.py",
    "schema.sql", "seed.sql", "stage3.sql", "requirements.txt", "README.md",
    "DATABASE_DESIGN.md", "STAGE2_DEMO.md", "STAGE3_DEMO.md", "STAGE3_DEPLOYMENT.md",
    "verify_stage3.py", "explain_stage3.py", ".gitignore",
    "deploy/install.sh", "deploy/package.sh",
]
files.extend(str(path) for path in Path("static").iterdir() if path.suffix in {".html", ".css", ".js"})
with ZipFile("static/source-code.zip", "w", ZIP_DEFLATED) as archive:
    for filename in files:
        archive.write(filename)
PYTHON
tar -czf /tmp/soccer-scouting-stage3.tar.gz \
    main.py database.py setup_database.py migrate_stage3.py schema.sql seed.sql stage3.sql \
    requirements.txt static deploy/install.sh README.md DATABASE_DESIGN.md STAGE3_DEMO.md STAGE3_DEPLOYMENT.md
echo /tmp/soccer-scouting-stage3.tar.gz
