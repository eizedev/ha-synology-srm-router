"""The oldest supported Home Assistant is `homeassistant` in hacs.json; CI runs the tests on it."""

from __future__ import annotations

import json
from pathlib import Path

from awesomeversion import AwesomeVersion
from homeassistant.const import __version__
import pytest

ROOT = Path(__file__).parents[1]
MINIMUM = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))["homeassistant"]


@pytest.mark.parametrize("page", ["README.md", "docs/installation.md"])
def test_the_docs_name_the_minimum(page: str) -> None:
    assert f"Assistant {MINIMUM} or newer" in " ".join(
        (ROOT / page).read_text(encoding="utf-8").split()
    )


def test_the_demo_runs_the_minimum() -> None:
    requirements = (ROOT / "scripts/demo/requirements.txt").read_text(encoding="utf-8")
    assert f"homeassistant=={MINIMUM}" in requirements.splitlines()


def test_the_installed_home_assistant_is_not_older_than_the_minimum() -> None:
    # Both test jobs run a Home Assistant at or above the minimum: the locked one, and the oldest.
    assert AwesomeVersion(__version__) >= AwesomeVersion(MINIMUM)
