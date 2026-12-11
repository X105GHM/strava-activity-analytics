# Unit-Tests für die Einheitenhelper

Die Tests prüfen ausschließlich `src/Backend/helper/einheiten.py`. Sie laufen ohne API-Zugang, Aktivitätsdaten oder Frontend. Aufrufe mit bekannten Ein- und Ausgaben prüfen die Ergebnisse. Coverage zeigt, welche Anweisungen und Verzweigungen dabei ausgeführt wurden.

## Lokal ausführen

Im Projektstamm mit Python 3.12 unter Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

Unter Linux und macOS lautet der Interpreterpfad nach dem Anlegen der Umgebung `.venv/bin/python`. Pytest sammelt durch `pytest.ini` die Tests in `tests/`. Der Terminalbericht zeigt Anweisungen, Verzweigungen und fehlende Abdeckung für das Einheitenmodul.

Für den interaktiven HTML-Bericht den Testlauf um eine Option ergänzen und anschließend `htmlcov/index.html` im Browser öffnen:

```powershell
.\.venv\Scripts\python.exe -m pytest --cov-report=html
```

## Bekannte Fehler

Sowohl `kilometer_in_meter("2")` als auch `kilowatt_in_watt("2")` liefern einen String aus 1000 Zweien. Beide Funktionen multiplizieren den Eingabewert mit der Ganzzahl 1000. Python interpretiert diese Operation bei Strings als Wiederholung.

Die Tests erwarten für beide Aufrufe einen `TypeError`. Pytest meldet sie aktuell als `XFAIL`. Die Markierung gilt nur für diese beiden Testfälle. Sobald eine Funktion den erwarteten Fehler auslöst, meldet Pytest durch `strict=True` ein unerwartetes Bestehen und der Lauf schlägt fehl. Dann kann die Markierung für den behobenen Fall entfernt werden.

## GitHub Actions

[Der Workflow](../.github/workflows/einheiten-tests.yml) installiert bei Pushes und Pull Requests unter Ubuntu mit Python 3.12 die Testabhängigkeiten und startet denselben Befehl `python -m pytest`. Testergebnisse und Branch Coverage stehen im Protokoll des Schritts „Tests mit Branch Coverage ausführen“.
