"""Pin queue-guard to an action runtime supported by GitHub's hosted runners.

The queue guard runs on ``pull_request_target`` and is the repository's only automated
protected-file and overlap check.  A runtime incompatibility therefore fails before either
job gets a step, leaving every fork PR with a required check that cannot report its result.

This test is deliberately a small text check: loading the workflow would need a YAML
library that is not part of the service's dependency line, while the two action references
are the exact contract this regression protects.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / ".github" / "workflows" / "queue-guard.yml"


_ACTION = re.compile(r"^\s*- uses: actions/github-script@(\S+)\s*$", re.MULTILINE)


def test_queue_guard_uses_the_node20_compatible_script_runtime():
    """The guard must start on runners that cannot execute the node24 action line.

    Both jobs must stay on the same supported major.  A mixed pin would make one half of the
    guard disappear while the other still reports, which is worse than a visible failure.
    """
    versions = _ACTION.findall(WORKFLOW.read_text(encoding="utf-8"))
    assert versions == ["v7", "v7"], f"queue-guard action pins drifted: {versions!r}"
