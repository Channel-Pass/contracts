import os
import runpy
import subprocess
from pathlib import Path

version_checks = runpy.run_path(str(Path(__file__).with_name("check-version.py")))

PACKAGE_FILES = version_checks["PACKAGE_FILES"]

package_version = version_checks["package_version"]
read_version = version_checks["read_version"]


def next_version(current):
    major, minor, patch = map(int, current.split("."))
    return f"{major}.{minor + (patch == 9)}.{(patch + 1) % 10}"


def main():
    version = package_version()

    previous = []
    for path, section in PACKAGE_FILES.items():
        result = subprocess.run(
            ["git", "show", f"HEAD^:{path}"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            previous.append(read_version(result.stdout, section))

    tag = subprocess.run(
        ["git", "rev-parse", "--verify", f"refs/tags/v{version}^{{commit}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()

    bumped = (
        tag.returncode == 0
        and tag.stdout.strip() != head
        and len(previous) == len(PACKAGE_FILES)
        and all(item == version for item in previous)
    )

    if bumped:
        updated = next_version(version)
        for path in PACKAGE_FILES:
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(f'version = "{version}"', f'version = "{updated}"', 1),
                encoding="utf-8",
            )

        version = updated

    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write(f"version={version}\nbumped={str(bumped).lower()}\n")


if __name__ == "__main__":
    main()
