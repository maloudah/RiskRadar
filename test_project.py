import pandas as pd
import pytest

from project import (dagrendementen, gemiddelde_correlatie, lees_percentage, max_daling, niveau,
                     risicoscore, volatiliteit)


def test_lees_percentage():
    assert lees_percentage("40") == 0.40
    assert lees_percentage("12,5%") == 0.125
    assert lees_percentage("abc") is None
    assert lees_percentage("0") is None
    assert lees_percentage("150") is None


def test_dagrendementen():
    koersen = pd.DataFrame({"A": [100, 110, 99]})
    assert list(dagrendementen(koersen)["A"]) == pytest.approx([0.10, -0.10])


def test_volatiliteit():
    assert volatiliteit(pd.Series([0.01, -0.01, 0.01, -0.01])) > 0
    assert volatiliteit(pd.Series([0.01, 0.01, 0.01])) == 0


def test_max_daling():
    # 100 -> 120 -> 60: daling van 50% vanaf de top
    assert max_daling(pd.Series([0.20, -0.50])) == pytest.approx(-0.50)
    # daling direct na de inleg telt ook
    assert max_daling(pd.Series([-0.20, 0.50])) == pytest.approx(-0.20)


def test_gemiddelde_correlatie():
    r = pd.DataFrame({"A": [0.01, -0.02, 0.03], "B": [0.02, -0.04, 0.06]})
    assert gemiddelde_correlatie(r) == pytest.approx(1.0)
    assert gemiddelde_correlatie(r[["A"]]) is None


def test_risicoscore():
    assert risicoscore(0, 0, 0) == 1
    assert risicoscore(1.0, -0.9, 1.0) == 10
    assert risicoscore(0.20, -0.30, None) == 6  # 1 + 9 * 0.5 = 5,5 -> 6


def test_niveau():
    assert niveau(2) == "laag risico"
    assert niveau(5) == "gemiddeld risico"
    assert niveau(9) == "hoog risico"
