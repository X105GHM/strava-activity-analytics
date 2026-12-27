# Sprint 4 (26.11. - 10.12.)
PO: Phil Bitter
Scrum Master: Daniel Wild
## Planning

### Sprintziel:
 Vervollständigung aller Offenen Tasks aus dem 3. Sprint, da dort viele übrig geblieben sind. In Folge der hohen Priorität dieser Vergangen Backlogs zu neuen müssen dieses erst beendet werden, bevor mit weiteren gestartet werden kann. 
Dennoch soll der Code auf die SOLID-Kriterien überprüft werden.

### Stories:
- #53 Diagramm um Achsen-Umschaltung und Zoom erweitern
    - #54 X-Achse umschaltbar machen
- #76 Datenbasierte Erkenntnisgewinnung definieren
- #81 Streamlit-Übersicht: Trainingsauswahl ergänzen und Teile zusammenführen
- #89 Streamlit: Zonen-, Geschwindigkeits- und Höhendiagramme plotten
    - #87 Herzfrequenzzonen berechnen
    - #88 Leistungszonen berechnen
- #91 Projektinfo (Application) unten in der Streamlit-App anzeigen
- #97 LOP Frontend <-> Backend
    - #98 Klassen/Dictionary erweitern
- #100 Teamliste an D.Wild per E-Mail
- #101 Prüfung des Codes auf SOLID-Kriterien
    - #102 Danilo - Code auf SOLID-Kriterien prüfen
    - #103 Moritz - Code auf SOLID-Kriterien prüfen
    - #104 Matthias - Code auf SOLID-Kriterien prüfen
    - #105 Phil - Code auf SOLID-Kriterien prüfen
    - #106 Nils - Code auf SOLID-Kriterien prüfen
    - #107 Leopold - Code auf SOLID-Kriterien prüfen
- #108 Normierte Darstellung mehrerer Messwerte im Diagramm
- #110 Zentrale Datenschnittstelle (interface.py) als einzige Datenquelle in der App für Frontend und Backend
- #111 Sprint-Dokumentation aufarbeiten und vervollständigen (sprint1.md bis sprint4.md)
- #114 Aktualisierung der Readme


## Review

**Ziel erreicht?** Größtenteils

- **Fertig:** #91, #98, #100, #102, #105, #106, #110, #111, #114
- **Zurück ins Backlog:** #53, #54, #76, #81, #87, #88, #89, #97, #101, #103, #104, #107, #108

### Feedback
#### Ergebnis
- Entwicklung einer zentralen Schnittstelle zwischen REST-API, Backend und Frontend mit der Datei Interface.py.
    - Die Interface.py ist die einzige Datenquelle der App und wir vom Backend für Auswertungen sowie vom Frontend für die Datendarstellung verwendet. In Folge dessen können doppel kopien vermieden werden.
- Der Footer ist fertig und gemerget und wartet nun auf seine einbindung das komplette Streamlitkonsturkt.
- Dokumentation: README aktualisiert , Sprint-Dokumentation aufgearbeitet .
- Organisation: Teamliste an Prof. Wild übermittelt.
=> Der Fokus dieses Sprints lag vor allem auf dem Fundament, der Schnittstelle und der neu gelernten Kriterien der Codequalität statt auf neuen sichtbaren Features.

#### Offen
- Herzfrequenz- und Leistungszonen sind noch in Bearbeitung bzw. im Review, das Plotten in Streamlit und die Verknüpfung konnte folgedessen noch nicht begonnen werden.
- Verbesserung der bereits bestehenden einzelnen Komponenten für Streamlit (großteils comitted aber noch nicht mittels Pull Request auf dem Hauptzweig, oder zusammengeführt)
    - Übersicht,
    - interaktives Diagramm mit Achsen-Umschaltung
    - Zoom und Bereichs-Slider
- Normierte Darstellung mehrerer Messwerte in einem Diagramm fehlt ebenfalls, ist jedoch durch das Backlog interaktives Diagramm mit Achsen-Umschaltung geblockt.
- SOLID-Prüfungen, ist eine Task die bis Ende des Projektes bleibt, da jeder Code die SOLID-Kriterien erfüllen sollte.

## Retro

### Was lief gut
- Wir haben Probleme und Hürden in unserem Code für zukünftige Features erkannt. Dies führte zu einer schnellen und unkomplizierten Einigung, zunächst das Fundament zu verbessern, anstatt neue Features zu entwickeln. Dabei zeigte sich einmal mehr die gute Absprache und Kompromissfähigkeit in unserem Team.
- Des Weiteren verlief die Weiterentwicklung von Streamlit-Komponenten und die Verbesserung bestehender Komponenten gut. Dadurch konnte beim Sprint-Meeting bereits eine teilweise funktionierende, komplette Version gezeigt werden, die sogar auf kausale Einflüsse wie neu entstandene Trainings reagieren kann.

### Was haben wir gelernt
- Es ist zu bedenken, dass eine Änderung des Fundaments signifikante Auswirkungen auf die Arbeitsmaßnahmen haben kann. Dies kann dazu führen, dass die innerhalb eines Sprints geplanten Maßnahmen nicht mehr realisierbar sind.
- Aufgrund der Entwicklung zusätzlicher Features und deren Implikationen kam es im Bereich der Schnittstelle zu Verzögerungen, die bei der Planung des Sprints nicht in diesem Ausmaß berücksichtigt wurden. Um das Projekt vor erheblichen Verzögerungen zu bewahren und eine zu hohe Abhängigkeit zu vermeiden, ist eine detaillierte Bewertung in Zukunft unerlässlich. Dabei ist darauf zu achten, dass keine kausalen Attribute entstehen, die das Vorhaben zum Stocken bringen könnten.
- Backlog-Einträge stärker konkretisieren. Große Einträge (z. B. das Zusammenführen aller Komponenten der Streamlit-Benutzeroberfläche) zwar festhalten, aber nicht als Ziel für das Sprintende setzen.
### Was hat gefehlt
- Ein frühzeitiger Überblick über Abhängigkeiten zwischen den Aufgaben und ihrem Individuellen Arbeitspensum z. B. zwischen Schnittstelle, Zonenberechnung und Darstellung in Streamlit.
- Das einplanen von etwas mehr Zeit für Pull Requests, Reviews und das Zusammenführen vor Sprintende.
- Ein kurzer Zwischenstand zur Sprintmitte, um Blockaden früher zu erkennen.
### Maßnahme
- **Was:** Pull Request spätestens zur internen Deadline (z. B. Dienstagabend) erstellen, nicht erst nach der Fertigstellung aller Teile. Ein Task gilt erst als fertig, wenn der Pull Request gemergt ist. Reviews und Merge laufen spätestens am Mittwoch. 
- **Wer:** Alle
- **Bis wann:** Sprint-Planung Sprint 5

- **Was:** Keine eingen erstellung halbfertiger Backlogeinträge ein Tag vor Sprint ende, da diese meist für den PO schwer nachzuvollziehen sind. => Wunsch mit in das Meeting nehmen und dann auf einen Eintrag warten.
- **Wer:** Alle
- **Bis wann:** Sprint-Planung Sprint 5