"""The git settings `temp_dir_inside` gives every git process a test starts."""

import subprocess
from pathlib import Path

import pytest
from plumbum import local

from tests.integration.boilerplate.composition.temp_dir import temp_dir_inside

SETTINGS = [
    pytest.param("core.autocrlf", id="lf-checkouts"),
    pytest.param("maintenance.auto", id="no-background-maintenance"),
]


@pytest.mark.parametrize("setting", SETTINGS)
class TestGitSettings:
    """Both ways the suite starts git see the setting turned off."""

    def test_a_subprocess_sees_it_off(self, setting: str, tmp_path: Path) -> None:
        with temp_dir_inside(tmp_path):
            value = subprocess.run(
                ["git", "config", "--get", setting],
                capture_output=True,
                text=True,
                check=False,
            ).stdout

        assert value.strip() == "false"

    def test_copiers_git_sees_it_off(self, setting: str, tmp_path: Path) -> None:
        with temp_dir_inside(tmp_path):
            _, value, _ = local["git"].run(["config", "--get", setting], retcode=None)

        assert value.strip() == "false"
