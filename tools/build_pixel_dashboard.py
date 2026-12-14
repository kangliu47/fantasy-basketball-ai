"""Build the private dashboard zipapp with only audited runtime source and CSS."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


def build(output: Path) -> None:
    repo = Path(__file__).resolve().parents[1]
    with TemporaryDirectory(dir=output.parent) as work:
        archive = Path(work) / "dashboard.pyz"
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
            bundle.writestr("__main__.py", "from pixel_dashboard.server import main\nmain()\n")
            for filename in (
                "__init__.py",
                "contract.py",
                "evidence.py",
                "page.py",
                "server.py",
                "dashboard.css",
            ):
                bundle.write(
                    repo / "tools" / "pixel_dashboard" / filename, f"pixel_dashboard/{filename}"
                )
            bundle.write(repo / "docs" / "showcase-theme.css", "pixel_dashboard/showcase-theme.css")
            bundle.write(
                repo / "frontend/src/app/core/phone-workspace.json",
                "pixel_dashboard/phone-workspace.json",
            )
        archive.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
