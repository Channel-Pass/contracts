from importlib.resources import files
from pathlib import Path
from shutil import copyfile

from grpc_tools import protoc
from setuptools import setup
from setuptools.command.build_py import build_py


class BuildContracts(build_py):
    def run(self):
        super().run()

        root = Path("proto")
        output = Path(self.build_lib)
        schemas = sorted(root.rglob("*.proto"))

        if not schemas:
            raise RuntimeError("No Protocol Buffers contracts found")

        result = protoc.main(
            [
                "grpc_tools.protoc",
                f"-I{root}",
                f"-I{files('grpc_tools').joinpath('_proto')}",
                f"--python_out={output}",
                f"--pyi_out={output}",
                f"--grpc_python_out={output}",
                *(str(schema) for schema in schemas),
            ]
        )

        if result:
            raise RuntimeError(
                f"Protocol Buffers generation failed with exit code {result}"
            )

        for schema in schemas:
            copyfile(schema, output / schema.relative_to(root))


setup(cmdclass={"build_py": BuildContracts})
