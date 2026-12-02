"""Tests for export.exportResults.

The gradHZ / gradHZH cooling levels add per-section lists to dict_df (DTZ,
HeatCoeffZ): dict entries without any DataFrame must be skipped, not
concatenated.
"""

from types import SimpleNamespace

import pandas as pd

from python_magnetworkflows.export import exportResults


def test_dict_entry_without_dataframe_is_skipped(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    args = SimpleNamespace(debug=False, cfgfile="M-cfpdes-thelec-Axi-sim.cfg")
    dict_df = {
        "I": {
            "target": 1000.0,
            "flow": 0.1,
            "Tout": 300.0,
            "L": 0,
            "Flux": {"Flux": pd.DataFrame({"A_Slit1": [1.0e5]})},
            "DTZ": {"dTwZ_A_Slit1": [1.0, 2.0, 3.0]},
        }
    }
    table_final = pd.DataFrame({"measures": ["U"]})

    table_final, _ = exportResults(args, {}, pd.DataFrame(), table_final, dict_df)

    assert "I[A]" in table_final.columns
    assert (tmp_path / "Flux.measures" / "values.csv").exists()
    assert not (tmp_path / "DTZ.measures").exists()
