"""Load the phone entry contract shared with the Mac workspace navigation."""

import json
from importlib.resources import files
from pathlib import Path
from urllib.parse import urlsplit

resource = files(__package__) / "phone-workspace.json"
if not resource.is_file():
    resource = Path(__file__).resolve().parents[2] / "frontend/src/app/core/phone-workspace.json"
data = json.loads(resource.read_text(encoding="utf-8"))
url = urlsplit(data["localUrl"])
if (
    type(data["version"]) is not int
    or data["version"] < 1
    or url.scheme != "http"
    or url.hostname != "127.0.0.1"
    or url.port is None
    or url.port < 1024
    or url.username is not None
    or url.path != "/"
    or url.query
    or url.fragment
):
    raise ValueError("Invalid phone workspace contract.")
VERSION: int = data["version"]
LOCAL_PORT = url.port
