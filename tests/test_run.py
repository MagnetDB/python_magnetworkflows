"""
Tests for python_magnetworkflows.run

All tests in this file are pure Python — no feelpp dependency: the generated
shell script is captured instead of being executed.
"""

import sys

import pytest

from python_magnetworkflows import run


@pytest.fixture()
def cfgfile(tmp_path):
    """Write <basedir>/mean/test.cfg as expected by run.py."""
    cfg = tmp_path / "mean" / "test.cfg"
    cfg.parent.mkdir()
    cfg.write_text("directory=cfpdes-test/M1\n[cfpdes]\nmesh.filename=$cfgdir/M1_p1.json\n")
    return cfg


def generated_script(monkeypatch, cfgfile, *extra):
    """Run run.main() and return the content of the shell script it generates."""
    captured = {}

    def fake_run(cmd, check):
        with open(cmd[1]) as f:
            captured["script"] = f.read()

    monkeypatch.setattr(run.subprocess, "run", fake_run)
    argv = ["run", "commissioning", "--cfgfile", str(cfgfile), "--mdata", "{}", "--coolings", "mean", *extra]
    monkeypatch.setattr(sys, "argv", argv)
    assert run.main() == 0
    return captured["script"]


def command_line(script):
    return next(line for line in script.splitlines() if line.startswith("mpiexec"))


def test_eps_and_heattol_forwarded(monkeypatch, cfgfile):
    cmd = command_line(generated_script(monkeypatch, cfgfile, "--eps", "1e-5", "--heatTol", "0.005"))
    assert "--eps 1e-05" in cmd
    assert "--heatTol 0.005" in cmd


def test_eps_and_heattol_omitted_by_default(monkeypatch, cfgfile):
    """Without the options, the commissioning/cli defaults apply."""
    cmd = command_line(generated_script(monkeypatch, cfgfile))
    assert "--eps" not in cmd
    assert "--heatTol" not in cmd
