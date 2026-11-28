import os
import tomllib
from pathlib import Path

PACKAGE_FILES = {
    Path("Cargo.toml"): "package",
    Path("pyproject.toml"): "project",
}


def read_version(text, section):
    return tomllib.loads(text)[section]["version"]


def package_version():
    versions = [
        read_version(path.read_text(encoding="utf-8"), section)
        for path, section in PACKAGE_FILES.items()
    ]

    if len(set(versions)) != 1:
        raise SystemExit(f"package versions must match: {versions}")

    return versions[0]


if __name__ == "__main__":
    version = package_version()
    expected = os.environ.get("EXPECTED_VERSION", "").removeprefix("v")

    if expected and version != expected:
        raise SystemExit(
            f"release version {expected} does not match package version {version}"
        )

    print(f"validated package version {version}")
