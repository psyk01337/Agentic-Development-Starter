"""Write the API description that the front end generates its types from.

uv run python -m notes_api.export_openapi ../frontend/openapi.json
"""

import json
import sys
from pathlib import Path

from notes_api.main import app

if __name__ == "__main__":
    text = json.dumps(app.openapi(), indent=2) + "\n"
    Path(sys.argv[1]).write_text(text, encoding="utf-8", newline="\n")
