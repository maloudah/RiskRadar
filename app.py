"""Webversie van RiskRadar. Start met: python app.py  en open http://127.0.0.1:5000"""

import os

from flask import Flask, render_template, request

from project import analyseer, lees_percentage

app = Flask(__name__)

# Voorbeelden die als keuzelijst bij het tickerveld verschijnen (je mag ook iets anders typen)
TICKERS = {
    "AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "NVIDIA", "TSLA": "Tesla", "AMZN": "Amazon",
    "ASML.AS": "ASML (Amsterdam)", "SHELL.AS": "Shell (Amsterdam)", "ADYEN.AS": "Adyen (Amsterdam)",
    "VWRL.AS": "Vanguard FTSE All-World ETF", "IWDA.AS": "iShares MSCI World ETF",
    "VT": "Vanguard Total World ETF", "SPY": "S&P 500 ETF", "QQQ": "Nasdaq-100 ETF",
    "BND": "Obligaties VS ETF", "GLD": "Goud ETF",
}


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html", tickers=TICKERS)

    tickers, gewichten = [], []
    for i in range(5):
        ticker = request.form.get(f"ticker{i}", "").strip().upper()
        if ticker:
            tickers.append(ticker)
            gewichten.append(lees_percentage(request.form.get(f"pct{i}", "")))

    if not tickers:
        return render_template("index.html", tickers=TICKERS, fout="Vul minstens één ticker in.")
    if None in gewichten or abs(sum(gewichten) - 1) > 0.001:
        return render_template("index.html", tickers=TICKERS, fout="De percentages moeten samen 100 zijn.")

    os.makedirs("static", exist_ok=True)
    try:
        uitslag = analyseer(tickers, gewichten, "static/grafiek.png")
    except ValueError as fout:
        return render_template("index.html", tickers=TICKERS, fout=str(fout))

    return render_template("index.html", tickers=TICKERS, uitslag=uitslag, portfolio=zip(tickers, gewichten))


if __name__ == "__main__":
    app.run(debug=True)
