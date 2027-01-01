import importlib

import pytest


@pytest.mark.parametrize(
    "name", ["service", "client", "fastapi", "uvicorn", "pyrage", "stem.control"]
)
def test_imports(name):
    importlib.import_module(name)
