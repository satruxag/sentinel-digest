"""Fonte incentivitalia: mapping dei record open data -> Item, senza rete."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sentinel_digest.sources.incentivitalia import IncentiviItaliaSource, _rows, _text  # noqa: E402


def test_dedupe_regioni_rimuove_duplicati():
    # il campo Regioni della fonte contiene duplicati reali (osservato 28/12/2026)
    val = ["Veneto", "Trentino-Alto Adige/Sudtirol", "Veneto", "Lombardia", "lombardia"]
    assert _text(val, dedupe=True) == "Veneto, Trentino-Alto Adige/Sudtirol, Lombardia"
    assert _text(val) .count("Veneto") == 2  # senza dedupe i duplicati restano


def test_rows_tollera_wrapper_e_tipicita():
    assert _rows([{"Titolo": "x"}, "spazzatura", None]) == [{"Titolo": "x"}]
    assert _rows({"data": [{"Titolo": "y"}]}) == [{"Titolo": "y"}]
    assert _rows("niente") == []


def test_formato_data_reale_della_fonte_e_iso():
    # la fonte usa date ISO "YYYY-MM-DD", non formati italiani
    from sentinel_digest.sources.incentivitalia import _day

    d = _day("2026-06-19")
    assert d is not None and d.year == 2026 and d.month == 6
    assert _day("") is None
