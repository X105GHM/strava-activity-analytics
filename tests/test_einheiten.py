"""Unit-Tests für die numerischen Umrechnungen und Anzeigeformate."""

import math

import pytest

from src.Backend.helper import einheiten as e


@pytest.mark.parametrize(("von", "nach", "wert", "erwartet"), [
    ("ms", "s", 1250, 1.25),
    ("s", "ms", 0.125, 125),
    ("min", "h", 90, 1.5),
    ("h", "min", 0.5, 30),
    ("min", "s", -2, -120),
    ("h", "ms", 1, 3_600_000),
    ("s", "s", 0, 0),
])
def test_zeit_umrechnen(von, nach, wert, erwartet):
    assert e.zeit_umrechnen(wert, von, nach) == pytest.approx(erwartet)


def test_fehlender_zeitwert():
    assert e.zeit_umrechnen(None, "s", "min") is None


@pytest.mark.parametrize(("von", "nach"), [("Tag", "s"), ("s", "Tag")])
def test_unbekannte_zeiteinheit(von, nach):
    with pytest.raises(KeyError):
        e.zeit_umrechnen(1, von, nach)


@pytest.mark.parametrize(("umrechnen", "wert", "erwartet"), [
    (e.m_s_in_km_h, 2.5, 9),
    (e.km_h_in_m_s, 9, 2.5),
    (e.meter_in_kilometer, 1250, 1.25),
    (e.kilometer_in_meter, 1.25, 1250),
    (e.watt_in_kilowatt, 250, 0.25),
    (e.kilowatt_in_watt, 0.25, 250),
    (e.kilojoule_in_wh, 36, 10),
    (e.wh_in_kilojoule, 10, 36),
])
def test_umrechnung_und_fehlender_wert(umrechnen, wert, erwartet):
    assert umrechnen(wert) == pytest.approx(erwartet)
    assert umrechnen(0) == 0
    assert umrechnen(None) is None


def test_numerische_umrechnung_gibt_sonderwerte_weiter():
    assert math.isnan(e.m_s_in_km_h(math.nan))
    assert e.meter_in_kilometer(math.inf) == math.inf


@pytest.mark.parametrize(("sekunden", "erwartet"), [
    (0, "00:00:00"),
    (3661, "01:01:01"),
    (59.49, "00:00:59"),
    (59.5, "00:01:00"),
    (3599.5, "01:00:00"),
    (360_001, "100:00:01"),
])
def test_formatiere_dauer(sekunden, erwartet):
    assert e.formatiere_dauer(sekunden) == erwartet


@pytest.mark.parametrize(("minuten", "erwartet"), [
    (5.5, "5:30"),
    (1.125, "1:08"),  # 67,5 Sekunden werden aufgerundet.
    (5.999, "6:00"),
    (0, None),
])
def test_formatiere_pace(minuten, erwartet):
    assert e.formatiere_pace(minuten) == erwartet


@pytest.mark.parametrize("formatieren", [e.formatiere_dauer, e.formatiere_pace])
@pytest.mark.parametrize("wert", [None, -1, math.nan, math.inf, -math.inf])
def test_ungueltiger_anzeigewert(formatieren, wert):
    assert formatieren(wert) is None


def test_zeitwert_als_string():
    with pytest.raises(TypeError):
        e.zeit_umrechnen("2", "s", "ms")


# Nur das Ausbleiben des TypeError ist bei diesen beiden Funktionen bekannt.
string_wiederholung = pytest.mark.xfail(
    strict=True, raises=pytest.fail.Exception, reason="String * 1000 wiederholt den Text"
)


@pytest.mark.parametrize("funktion", [
    e.m_s_in_km_h, e.km_h_in_m_s, e.meter_in_kilometer,
    pytest.param(e.kilometer_in_meter, marks=string_wiederholung),
    e.watt_in_kilowatt,
    pytest.param(e.kilowatt_in_watt, marks=string_wiederholung),
    e.kilojoule_in_wh, e.wh_in_kilojoule, e.formatiere_dauer, e.formatiere_pace,
])
def test_string_als_eingabe(funktion):
    with pytest.raises(TypeError):
        funktion("2")
