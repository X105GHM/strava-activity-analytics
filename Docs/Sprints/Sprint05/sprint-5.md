# Sprint 4 (10.12. - 31.12.)
PO: Phil Bitter
Scrum Master: Daniel Wild
## Planning

### Sprintziel:
Abschluss der offenen Aufgaben aus Sprint 4, vor allem Diagramme, Zonenberechnung und die Streamlit-Übersicht. Zusätzlich sollen neue Trainingsstatistiken (Woche und Monate) umgesetzt, die Ordnerstruktur in Frontend und Backend festlegt und die Codequalität durch Tests, PEP 8 und SOLID verbessert werden.

### Stories:
- #53 Diagramm um Achsen-Umschaltung und Zoom erweitern
    - #54 X-Achse umschaltbar machen
- #76 Datenbasierte Erkenntnisgewinnung definieren
- #81 Streamlit-Übersicht: Trainingsauswahl ergänzen und Teile zusammenführen
- #89 Streamlit: Zonen-, Geschwindigkeits- und Höhendiagramme plotten
    - #87 Herzfrequenzzonen berechnen
    - #88 Leistungszonen berechnen
- #104 Matthias - Code auf SOLID-Kriterien prüfen
- #108 Normierte Darstellung mehrerer Messwerte im Diagramm
- #115 Frontend: neue Ordnerstruktur festlegen
- #118 Umsetzung der PEP-8-Standards
- #119 Backend: neue Ordnerstruktur festlegen
- #121 Implementierung von Tests
- #122 Trainingszeit pro Woche berechnen
- #123 Git-switch-overview-Datei löschen
- #124 Wochen-/Monatskilometer
- #127 Berechnung der Aktivitäten nach Woche / Monat
- #128 Visualisierung der Trainingsstatistiken auf der Seite „Auswertungen“
- #129 Dokumentation erstellen und vervollständigen


## Review

**Ziel erreicht?** Größtenteils

- **Fertig:** #53, #54, #76, #81, #87, #88, #108, #115, #118, #119, #121, #122, #123, #124, #127, #129
- **Zurück ins Backlog:**   #89, #104,  #128, 
### Feedback
#### Ergebnis
- Das Diagramm wurde mit einer Skalierungsfunktion (Zoom) erweitert, die Möglichkeit einer umschaltbaren Achse wurde auf die TODO liste für eine weitere Version gepackt.
- Das normieren mehrere Messwerte in einem Diagramm wurde in Folge des Zeitmangels für eine weitere Version in Planung genommen.
- Die Berechnung der Leistungszonen ist abgeschlossen.
- Die Berechnung der Herzfrequenzzonen ist abgeschlossen.
- Trainingszeiten Berechnungen pro Woche sowie Wochen- und Monatskilometer sind umgesetzt.
- Die neuen Ordnerstrukturen für Frontend und Backend wurden festgelegt und implementiert.
- Die Implementierung der Tests wurde durchgeführt und die Git-Switch-Overview-Datei wurde gelöscht. Aufgrund des limitierten Zeitrahmens wurden die Tests nach vorheriger Absprache auf die wesentlichen Fälle reduziert. Es wurde festgestellt, dass alle 50 Tests bestanden haben. Demzufolge ist das Einheitenmodul zu 100 % abgedeckt.
- Die datenbasierte Erkenntnisgewinnung wurde ebenfalls in eine neue Version verschoben.
- Alle einzel Komponenten der Streamlit-Benutzeroberfläche wurden implementiert und sind somit als gesamt Website(APP) abrufbar.

#### Offen
- Implementierun der Herzfrequenz- und Leistungszonen berechnung
- Visualisierung der Trainingsstatistiken (Trainingsdistanz, Trainingsdauer,Trainingsumfang im Zeitverlauf) auf der Seite „Auswertungen“
- SOLID-Prüfungen, ist eine Task die bis Ende des Projektes bleibt, da jeder Code die SOLID-Kriterien erfüllen sollte.

## Retro

### Was lief gut
- Wir hatten ein hohes Arbeitstempo in diesem letzten Sprint, viele Tasks sind noch fertig gestellt worde um das Projekt finalisieren zu können.
- Im Team war die Motivation groß, noch mehr Features umzusetzen, musste jedoch in Relation zu den noch offen Tasks gesetzt werden, was gut funktioniert hat.
- Die Absprachen und die Organisation haben gut funktioniert.

### Was haben wir gelernt
- Es ist essenziell, dass eine Ordnerstruktur von sämtlichen Entwicklern kontinuierlich gepflegt wird. Andernfalls sind spätere Änderungen exakt zu planen und zeitlich abzustimmen, um größere Merge-Konflikte zu vermeiden.
-  Es ist wichtig, die externen Reviewer in die Betrachtung miteinzubeziehen, da eine Vernachlässigung dieser Komponente zu unberücksichtigten Kausalattributionen führen kann, welche folglich einen Mergekonflikt bedingen.

### Was hat gefehlt
- Eine frühzeitig festgelegte und gemeinsam eingehaltene Ordnerstruktur.
