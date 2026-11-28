import json
import os
import re
import subprocess
from importlib.resources import files
from pathlib import Path
from tempfile import TemporaryDirectory

from grpc_tools import protoc

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = "channelpass-contracts"


def generate_rust():
    metadata = json.loads(
        subprocess.check_output(
            ["cargo", "metadata", "--locked", "--no-deps", "--format-version", "1"],
            text=True,
            encoding="utf-8",
        )
    )
    package = next(
        package for package in metadata["packages"] if package["name"] == PACKAGE
    )

    messages = subprocess.check_output(
        ["cargo", "check", "--locked", "-p", PACKAGE, "--message-format=json"],
        text=True,
        encoding="utf-8",
    )
    output = next(
        Path(event["out_dir"])
        for event in map(json.loads, messages.splitlines())
        if event["reason"] == "build-script-executed"
        and event["package_id"] == package["id"]
    )

    entry = "channelpass_packages.rs"
    includes = re.findall(
        r'include!\("([^"]+\.rs)"\)', (output / entry).read_text(encoding="utf-8")
    )

    if not includes:
        raise RuntimeError("No Rust schemas were generated")

    return {
        Path(name): (output / name).read_text(encoding="utf-8")
        for name in [entry, *includes]
    }


def generate_python(output):
    proto = Path("proto")
    schemas = sorted(proto.rglob("*.proto"))

    if not schemas:
        raise RuntimeError("No Protocol Buffers contracts found")

    result = protoc.main(
        [
            "grpc_tools.protoc",
            f"-I{proto}",
            f"-I{files('grpc_tools').joinpath('_proto')}",
            f"--python_out={output}",
            f"--pyi_out={output}",
            f"--grpc_python_out={output}",
            *(str(schema) for schema in schemas),
        ]
    )

    if result:
        raise RuntimeError(f"Python generation failed with exit code {result}")

    return {
        path.relative_to(output): path.read_text(encoding="utf-8")
        for path in output.rglob("*")
        if path.is_file()
    }


def sync_sources(directory, sources, suffixes):
    for path in directory.rglob("*"):
        if (
            path.is_file()
            and path.suffix in suffixes
            and path.relative_to(directory) not in sources
        ):
            path.unlink()

    for relative, content in sources.items():
        path = directory / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")


def main():
    os.chdir(ROOT)

    with TemporaryDirectory() as directory:
        rust = generate_rust()
        python = generate_python(Path(directory))

    sync_sources(Path("generated/rust"), rust, {".rs"})
    sync_sources(Path("generated/python"), python, {".py", ".pyi"})


if __name__ == "__main__":
    main()
