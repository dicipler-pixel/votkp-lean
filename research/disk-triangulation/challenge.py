"""Reject duplicate, missing and degenerate center records."""

import json
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import certify

original = json.loads(Path("centers.json").read_text())
if not __debug__:
    raise SystemExit("enable assertions")
for case in ("duplicate", "missing", "degenerate"):
    data = deepcopy(original)
    points = data["8_16"]
    if case == "duplicate":
        points[1] = points[0]
    elif case == "missing":
        points.pop()
    else:
        points[0][0] = [0, 0]
    with (
        patch.object(Path, "read_text", return_value=json.dumps(data)),
        redirect_stdout(StringIO()),
    ):
        try:
            certify.main()
        except (AssertionError, ZeroDivisionError, ValueError):
            pass
        else:
            raise RuntimeError(f"accepted {case}")
    print("rejected", case)
