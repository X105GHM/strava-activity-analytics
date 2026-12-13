# Unit-Tests für die Einheitenhelper

Die [Pytest-Tests](test_einheiten.py) prüfen die Umrechnungen und Anzeigeformate in [einheiten.py](../src/Backend/helper/einheiten.py). Sie vergleichen Ergebnisse mit erwarteten Werten, etwa beim Runden von 59,5 Sekunden auf `00:01:00`. Außerdem prüfen sie den Umgang mit fehlenden und ungültigen Eingaben.

## Coverage

Die [Pytest-Konfiguration](../pytest.ini) begrenzt die Coverage-Messung auf das Einheitenmodul. Der Terminalbericht zeigt, welche Anweisungen und Verzweigungen beim Testlauf ausgeführt wurden. Im optionalen HTML-Bericht lassen sich diese Stellen direkt im Quelltext ansehen.

## Bekannte Fehler

`kilometer_in_meter("2")` und `kilowatt_in_watt("2")` liefern jeweils einen String aus 1000 Zweien. Python interpretiert die Multiplikation eines Strings mit der Ganzzahl 1000 als Wiederholung. Die Tests erwarten hier einen `TypeError`. Pytest kennzeichnet die beiden bekannten Abweichungen als `XFAIL`. Sobald eine Funktion den erwarteten Fehler auslöst, macht `strict=True` die überholte Markierung im Testergebnis sichtbar.

## GitHub Actions

[Der Workflow](../.github/workflows/einheiten-tests.yml) führt dieselben Tests bei Pushes und Pull Requests mit Python 3.12 auf Ubuntu, Windows und macOS aus. Jedes Betriebssystem erhält ein eigenes Testergebnis mit Branch Coverage. So zeigt ein Pull Request, ob die Umrechnungen und Formatierungen auf allen drei Plattformen die erwarteten Ergebnisse liefern.
