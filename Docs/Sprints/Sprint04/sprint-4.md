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
- **Zurück ins Backlog:** #53, #54, #76, #81, #87, #88, #89, #97, #101, #103, #104, #107, #108, #115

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


### Was haben wir gelernt


### Was hat gefehlt
-
### Maßnahme
- **Was:** Pull Request spätestens zur internen Deadline (z. B. Dienstagabend) erstellen, nicht erst nach der Fertigstellung aller Teile. Ein Task gilt erst als fertig, wenn der Pull Request gemergt ist. Reviews und Merge laufen spätestens am Mittwoch. 
- **Wer:** Alle
- **Bis wann:** Sprint-Planung Sprint 5

- **Was:** Keine eingen erstellung halbfertiger Backlogeinträge ein Tag vor Sprint ende, da diese meist für den PO schwer nachzuvollziehen sind. => Wunsch mit in das Meeting nehmen und dann auf einen Eintrag warten.
- **Wer:** Alle
- **Bis wann:** Sprint-Planung Sprint 5