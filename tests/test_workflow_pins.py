"""Verify CI workflows use immutable 40-char action SHAs and constrained docs."""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_DIR = REPO_ROOT / ".github" / "workflows"
USES_RE = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)")
SHA_REF_RE = re.compile(r"^[^@\s]+@[0-9a-f]{40}$")


def test_all_workflow_actions_are_sha_pinned():
    workflows = sorted(WORKFLOW_DIR.glob("*.yml"))
    assert workflows
    for wf in workflows:
        for line in wf.read_text(encoding="utf-8").splitlines():
            m = USES_RE.match(line)
            if m:
                ref = m.group(1).strip("'\"")
                assert SHA_REF_RE.match(ref), f"{wf.name} uses unpinned action {ref!r}"


def test_docs_workflow_uses_requirements_constraint_and_seo_assets_exist():
    ci_docs = (WORKFLOW_DIR / "ci_docs.yml").read_text(encoding="utf-8")
    assert "-c docs/requirements.txt" in ci_docs
    robots = (REPO_ROOT / "docs" / "source" / "robots.txt").read_text(encoding="utf-8")
    assert "Content-Signal: search=yes, ai-input=yes, ai-train=yes" in robots
    assert (REPO_ROOT / "docs" / "source" / "llms.txt").is_file()
