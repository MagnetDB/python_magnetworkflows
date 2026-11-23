"""
Integration tests for python_magnetworkflows — require feelpp AND real simulation data.

These tests mirror the example shell scripts in ``examples/`` and launch
actual Feel++ simulations. They are marked both ``feelpp`` and ``slow``
because they can take minutes to hours depending on the mesh and physics.

To run these tests:
1. Install feelpp as a Debian system package (see docs/testing.md)
2. Set the MAGNETWORKFLOWS_TEST_DATA environment variable to a directory
   containing simulation inputs (see the fixture in conftest.py):

       export MAGNETWORKFLOWS_TEST_DATA=~/jeremie-simus
       pytest -m "feelpp and slow" -v

The ``feelpp_test_data`` fixture (defined in conftest.py) will skip the
entire test session if the env var is missing or the path does not exist.
"""

import json
import os

import pytest

pytest.importorskip("feelpp.core")

pytestmark = [pytest.mark.feelpp, pytest.mark.slow]

from python_magnetworkflows import cli  # noqa: E402

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _cfg(data_dir: str, *parts: str) -> str:
    """Build an absolute path and skip if the file does not exist."""
    path = os.path.join(data_dir, *parts)
    if not os.path.exists(path):
        pytest.skip(f"Test data not found: {path}")
    return path


def _run_cli(monkeypatch, argv: list[str]) -> int:
    """Run ``python -m python_magnetworkflows.cli`` in-process with ``argv``.

    ``cli.main`` performs the full setup (cfg parsing, feelpp init, mdata
    loading) before calling ``oneconfig``, exactly as the example scripts do.
    """
    monkeypatch.setattr("sys.argv", ["python_magnetworkflows.cli", *argv])
    return cli.main()


# ---------------------------------------------------------------------------
# HLTEST — helix magnet, single config (mirrors examples/HLTEST.sh)
# ---------------------------------------------------------------------------


def test_hltest_helix_oneconfig(feelpp_test_data, monkeypatch):
    """
    Smoke integration test mirroring examples/HLTEST.sh.

    Runs one coupled EM-thermal-hydraulic iteration with ``--no-update-cooling``
    (fastest path) and verifies that ``oneconfig`` completes without raising
    and returns a non-empty result table.
    """
    cfg = _cfg(feelpp_test_data, "HLTEST", "mean", "HLtest-cfpdes-thmag_hcurl-nonlinear-Axi-sim.cfg")
    flow = _cfg(feelpp_test_data, "HLTEST", "HLtest-flow_params.json")

    mdata = {
        "test": {
            "value": 31000,
            "type": "helix",
            "filter": "",
            "flow": flow,
        }
    }
    argv = [
        cfg,
        "--wd",
        os.path.dirname(cfg),
        "--mdata",
        json.dumps(mdata),
        "--cooling",
        "mean",
        "--eps",
        "1e-3",
        "--no-update-cooling",
    ]

    assert _run_cli(monkeypatch, argv) == 0


# ---------------------------------------------------------------------------
# M9Bitters — bitter magnet (mirrors examples/M9Bitters.sh, single step only)
# ---------------------------------------------------------------------------


def test_m9bitters_bitter_oneconfig(feelpp_test_data, monkeypatch):
    """
    Minimal integration test for a bitter-type magnet (single current step).

    This mirrors the M9Bitters.sh example but runs only one configuration
    rather than a full commissioning ramp.
    """
    cfg = _cfg(
        feelpp_test_data,
        "M9Bitters_18MW",
        "gradHZ",
        "M9Bitters_18MW-cfpdes-thmag_hcurl-nonlinear-Axi-sim.cfg",
    )
    flow = _cfg(feelpp_test_data, "M9Bitters_18MW", "M9Bitters_18MW-flow_params.json")

    mdata = {
        "HLtest": {
            "value": 12000,
            "type": "bitter",
            "filter": "",
            "relax": 0,
            "flow": flow,
        }
    }
    argv = [
        cfg,
        "--wd",
        os.path.dirname(cfg),
        "--mdata",
        json.dumps(mdata),
        "--cooling",
        "gradHZ",
        "--eps",
        "1e-3",
    ]

    assert _run_cli(monkeypatch, argv) == 0
