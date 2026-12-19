# Copyright (c) 2026 Mark Buckwell and contributors
# SPDX-License-Identifier: MIT

from pathlib import Path
import tomllib

import pytest

from prodockit.branding import resolve_branding
from prodockit.zensical_macros import _get_repo_url

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def branding_project():
    return tomllib.loads((ROOT / "zensical.toml").read_text(encoding="utf-8"))["project"]


@pytest.fixture(scope="session")
def surrey_branding(branding_project):
    return resolve_branding(branding_project, _get_repo_url(cwd=ROOT)).variables["is_surrey"]
