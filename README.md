# RiskRadar (simpele versie)

Laat zien hoe risicovol een beleggingsportfolio is. Je voert 1 tot 5 aandelen of ETF's in, met het percentage van elk.
Het programma haalt 5 jaar koersen op via yfinance en berekent:

- **Volatiliteit**: standaardafwijking van de dagrendementen × √252
- **Maximale daling**: de grootste daling vanaf een eerdere top
- **Gemiddelde correlatie**: hoe sterk de aandelen samen bewegen
- **Risicoscore 1–10**: `1 + 9 × (0,5·V + 0,35·D + 0,15·C)`, met V = vol/40% en D = daling/60% (allebei maximaal 1) en C = de correlatie

## Gebruik

```
pip install -r requirements.txt
python app.py          (webversie: open http://127.0.0.1:5000)
python project.py      (terminalversie)
pytest test_project.py (tests)
```

`project.py` bevat alle berekeningen. `app.py` (Flask) en `templates/index.html` vormen de webpagina.
