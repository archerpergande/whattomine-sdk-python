"""Verify an installed distribution from an isolated environment."""

import inspect
import tomllib
from importlib.metadata import distribution
from importlib.resources import files
from pathlib import Path

from unofficial_whattomine import AsyncWhatToMine, WhatToMine, exceptions


def main() -> None:
    """Check the built package against the checkout before publishing."""
    with (Path(__file__).resolve().parents[1] / "pyproject.toml").open("rb") as config:
        project = tomllib.load(config)["project"]
    package = distribution("unofficial-whattomine")
    assert package.version == project["version"]
    assert package.metadata["License-Expression"] == "MIT"
    assert any(str(path).endswith("licenses/LICENSE") for path in package.files or ())
    assert files("unofficial_whattomine").joinpath("py.typed").is_file()
    assert not inspect.iscoroutinefunction(WhatToMine.close)
    assert inspect.iscoroutinefunction(AsyncWhatToMine.aclose)
    assert issubclass(exceptions.APIError, exceptions.WhatToMineError)
    print(f"Verified {package.name} {package.version}")


if __name__ == "__main__":
    main()
