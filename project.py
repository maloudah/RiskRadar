"""
RiskRadar - hoe risicovol is mijn portfolio?

Terminal:  python project.py
Browser:   python app.py   (en open http://127.0.0.1:5000)
"""

import sys

import numpy as np
import pandas as pd

HANDELSDAGEN = 252


def main():
    print("=== RiskRadar ===")
    tickers, gewichten = vraag_portfolio()
    try:
        uitslag = analyseer(tickers, gewichten)
    except ValueError as fout:
        sys.exit(str(fout))

    print(f"\nPeriode: {uitslag['start']} t/m {uitslag['eind']}")
    print(f"Volatiliteit per jaar: {uitslag['vol']:.1%}")
    print(f"Maximale daling:       {uitslag['daling']:.1%}")
    print(f"Gem. correlatie:       {uitslag['corr_tekst']}")
    print(f"Risicoscore:           {uitslag['score']}/10 ({uitslag['niveau']})")
    print("Grafiek opgeslagen als riskradar.png")


def analyseer(tickers, gewichten, grafiek="riskradar.png"):
    """Haalt koersen op en berekent alles. Geeft een dictionary met de uitkomsten."""
    koersen = haal_koersen(tickers)
    rendementen = dagrendementen(koersen)
    portfolio = rendementen @ np.array(gewichten)

    vol = volatiliteit(portfolio)
    daling = max_daling(portfolio)
    corr = gemiddelde_correlatie(rendementen)
    score = risicoscore(vol, daling, corr)
    maak_grafiek(portfolio, grafiek)

    return {
        "start": koersen.index[0].date(),
        "eind": koersen.index[-1].date(),
        "vol": vol,
        "daling": daling,
        "corr_tekst": "n.v.t." if corr is None else f"{corr:.2f}",
        "score": score,
        "niveau": niveau(score),
    }


def vraag_portfolio():
    """Vraagt 1 tot 5 tickers met gewichten tot alles klopt."""
    while True:
        try:
            aantal = int(input("Hoeveel aandelen/ETF's (1-5)? "))
            if 1 <= aantal <= 5:
                break
        except ValueError:
            pass
        print("Typ een getal van 1 t/m 5.")

    while True:
        tickers, gewichten = [], []
        for i in range(aantal):
            tickers.append(input(f"Ticker {i + 1}: ").strip().upper())
            gewichten.append(lees_percentage(input("  Percentage: ")))
        if None not in gewichten and abs(sum(gewichten) - 1) < 0.001:
            return tickers, gewichten
        print("De percentages moeten geldig zijn en samen 100 zijn. Probeer opnieuw.\n")


def lees_percentage(tekst):
    """'40' of '40,5' -> 0.40 / 0.405. Ongeldige invoer -> None."""
    try:
        waarde = float(tekst.replace(",", ".").replace("%", ""))
    except ValueError:
        return None
    if 0 < waarde <= 100:
        return waarde / 100
    return None


def haal_koersen(tickers, jaren=5):
    """Slotkoersen via yfinance (aangepast voor dividend)."""
    import yfinance as yf

    try:
        data = yf.download(tickers, period=f"{jaren}y", auto_adjust=True, progress=False)["Close"]
        data = data[tickers].dropna()
    except Exception:
        raise ValueError("Kon geen koersen ophalen. Check je internet en de tickers.")
    if len(data) < 20:
        raise ValueError("Te weinig koersdata. Klopt de ticker?")
    return data


def dagrendementen(koersen):
    """(koers vandaag - koers gisteren) / koers gisteren."""
    return koersen.pct_change().dropna()


def volatiliteit(rendementen):
    """Standaardafwijking van de dagrendementen, omgerekend naar een jaar."""
    return float(rendementen.std() * np.sqrt(HANDELSDAGEN))


def max_daling(rendementen):
    """Grootste daling vanaf een eerdere top (de inleg telt als eerste top)."""
    waarde = (1 + rendementen).cumprod()
    top = waarde.cummax().clip(lower=1)
    return float((waarde / top - 1).min())


def gemiddelde_correlatie(rendementen):
    """Gemiddelde correlatie van alle paren. Bij 1 aandeel: None."""
    corr = rendementen.corr().values
    n = len(corr)
    if n < 2:
        return None
    paren = [corr[i][j] for i in range(n) for j in range(i + 1, n)]
    return float(np.mean(paren))


def risicoscore(vol, daling, corr):
    """Score 1-10: gewogen combinatie van volatiliteit, daling en correlatie."""
    v = min(vol / 0.40, 1)
    d = min(abs(daling) / 0.60, 1)
    if corr is None:  # 1 aandeel: correlatie telt niet mee
        s = (0.5 * v + 0.35 * d) / 0.85
    else:
        s = 0.5 * v + 0.35 * d + 0.15 * max(corr, 0)
    return int(1 + 9 * s + 0.5)


def niveau(score):
    if score <= 3:
        return "laag risico"
    if score <= 6:
        return "gemiddeld risico"
    return "hoog risico"


def maak_grafiek(rendementen, bestand):
    import matplotlib
    matplotlib.use("Agg")  # tekenen zonder venster (werkt ook in de webversie)
    import matplotlib.pyplot as plt

    waarde = (1 + rendementen).cumprod() * 100
    plt.figure(figsize=(8, 4))
    plt.plot(waarde)
    plt.title("Waarde van 100 ingelegd")
    plt.savefig(bestand)
    plt.close()


if __name__ == "__main__":
    main()
