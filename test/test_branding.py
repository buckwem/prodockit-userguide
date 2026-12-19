# Copyright (c) 2025-2026 Mark Buckwell and contributors
# SPDX-License-Identifier: MIT

from pathlib import Path

import pytest

from prodockit.branding import resolve_branding

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize(
    ("host", "surrey"),
    [
        ("gitlab.surrey.ac.uk", True),
        ("surrey.ac.uk", True),
        ("GitLab.Surrey.AC.UK.", True),
        ("github.com", False),
        ("", False),
        ("notsurrey.ac.uk", False),
        ("surrey.ac.uk.example.com", False),
    ],
)
def test_branding_hostname(branding_project, monkeypatch, host, surrey):
    project = {**branding_project, "site_url": "", "repo_url": ""}
    monkeypatch.setenv("CI_SERVER_HOST", host)
    branding = resolve_branding(project, "")
    assert branding.variables["is_surrey"] == surrey
    variant = "surrey" if surrey else "default"
    assert branding.assets == {
        f"assets/logo_{colour}.png": f"assets/logo_{variant}_{colour}.png"
        for colour in ("black", "white")
    }


def test_published_logos_match_the_selected_profile(surrey_branding):
    variant = "surrey" if surrey_branding else "default"
    for colour in ("black", "white"):
        source = REPO_ROOT / f"docs/assets/logo_{variant}_{colour}.png"
        published = REPO_ROOT / f"public/assets/logo_{colour}.png"
        assert published.read_bytes() == source.read_bytes()


def test_logo_css_references_files_not_inlined_data():
    """The swap only works because the stylesheet points at these files by
    relative url(). It previously inlined them as base64 data: URIs, which
    would make the copy a silent no-op - the header logo would never change
    however the detection went.

    prodockit.pdf's own _inline_css_urls() re-inlines them for the PDF, so
    the relative references cost nothing there.
    """
    shared_css = (REPO_ROOT / "docs" / "stylesheets" / "pdk.css").read_text(
        encoding="utf-8"
    )
    css = (REPO_ROOT / "docs" / "stylesheets" / "branding.css").read_text(
        encoding="utf-8"
    )
    config = (REPO_ROOT / "zensical.toml").read_text(encoding="utf-8")
    logo_rules = [line for line in css.splitlines() if ".md-logo img" in line or "logo_" in line]
    assert any("../assets/logo_white.png" in line for line in logo_rules)
    assert any("../assets/logo_black.png" in line for line in logo_rules)
    assert ".md-logo img" not in shared_css
    assert config.index('"stylesheets/pdk.css"') < config.index(
        '"stylesheets/branding.css"'
    ) < config.index('"stylesheets/extra.css"')
    assert "data:image/png;base64" not in css, (
        "a base64 logo payload is in branding.css - the branding swap would "
        "silently stop having any visible effect"
    )
