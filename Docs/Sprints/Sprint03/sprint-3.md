# Sprint 3 (12.11. - 26.11.)
PO: Phil Bitter
Scrum Master: Daniel Wild
## Planning

### Sprintziel:
 Die letzten 25 Aktivitätsdaten können mit einer API über einen externen Server aus Strava eingelesen und in einer zusammenhängenden Streamlitseite geploted werden. Die Daten werden dabei vereinheitlicht über das Datenmodell in Klassen sortiert, sodass es das Streamlit nur noch abrufen muss.
### Stories: 
- #83 Strava-Datenanbindung und Datenverarbeitung 
    - #84 REST-API bereitstellen und Server einrichten 
    - #85 Modul zur Kommunikation mit der REST-API implementieren 
    - #86 API-Daten in interne Datenobjekte übertragen 
    - #94 API liefert für dieselbe Aktivität unterschiedliche Namen in Liste und Detailansicht 
- #78 Einheitliche Standardkennzahlen im Datenmodell 
- #79 Duplikate beim Auswahlfilter verhindern 
- #50 Streamlit-Grundgerüst
    - #81 Übersicht: Trainingsauswahl ergänzen und Teile zusammenführen
    - #82 Daten aus dem Datenmodell verwenden
- #53 Diagramm um Achsen-Umschaltung und Zoom erweitern
    - #52 Interaktives Diagramm einbauen
    - #54 X-Achse umschaltbar machen
    - #55 Bereichs-Slider für Ausschnitt einbauen
- #89 Streamlit: Zonen-, Geschwindigkeits- und Höhendiagramme plotten
    - #87 Herzfrequenzzonen berechnen
    - #88 Leistungszonen berechnen
- #76 Datenbasierte Erkenntnisgewinnung definieren
- #91 Projektinfo (Application) unten in der Streamlit-App anzeigen
- #90 Sprint-Dokumentation aufarbeiten und vervollständigen (sprint1.md bis sprint3.md)

## Review

**Ziel erreicht?** Größtenteils

- **Fertig:** - #83, #84, #85, #86, #94, #78, #79, #82, #91, #90
- **Zurück ins Backlog:** #50, #52, #53, #54, #55, #76, #81, #87, #88, #89

### Feedback

#### Ergebnis
- Strava Aktivitäten werden mittels einer REST-API von einem externen Server (Danilo) einglesen
- Die einzelen Aktivitätsdaten werden in interne Datenobjekteübertragen und anschließend durch das durch das Datenmodell sortiert und mit einheitlichen Standardkennzahlen dargestellt. 
- Einzelne aktivitäten, mit unterschiedlichen Namen  werden erkannt und dirket bereinigt. 
- Erste Analysen der Herzfrequenzzonenberechnung sowie für die Leistungszonenberechnung waren möglich müssen jedoch noch verbessert werden.
- Ein erster Footer zur darstellung der wichtigsten APP-Informationen wurde versuchs weise entwickelt, wird aber ebenfalls nochmals in die nächste woche übernommen.
- Die einzelen Komponenten, wie Diagramme, Overview, Select-Drop-down funktionieren sind aber noch nicht main konform, weshalb auch diese als offen gelten und nochmals mit übernommen werden.

#### Offen
- Verbesserung der bereits bestehenden einzelnen Komponenten für Streamlit (großteils comitted aber noch nicht mittels Pull Request auf dem Hauptzweig, oder zusammengeführt)
    - Übersicht,
    - interaktives Diagramm mit Achsen-Umschaltung
    - Zoom und Bereichs-Slider
- Feinschliff und Anpassung der Herz und Leistungszonen Berechnung

## Retro

### Was lief gut
- Die Zusammenarbeit im Team war konstruktiv, Fragen wurden schnell beantwortet, und ohne großen trubel bearbeitet.
- Das Backend wurde innerhalb einer Woche neu strukturiert und aufgebaut, sodass sie als Grundlage für alle weiteren Frontend-Features gilt.
- Die Aufgabenverteilung war klarer als in Sprint 2, denn jeder hatte genau seine Tasks zugeordnet und sichtilich priorisiert, sodass zuerst die wichtigen Aufgaben P0 und anschließend die weniger wichtigen Aufgaben abgearbeitet wurden (P0, P1, P2, keine Prio).

### Was haben wir gelernt
- Den Umgang mit der REST-API
- Wie ein einheitliches Datenmodell das Frontend unabhäniger von dem Backend macht und somit in Zukunft zu Arbeitsersparnis und -vereinfachung führt
- Ein Task erst als fertig gilt, wenn er gemergt wurde. (Commiten ist gut aber die Definition of Done ist erst bei einem Merge-Befehl erreicht)
- Kleine, häufige Pull Request sind einfacher zu reviewen als ein großer am Ende.
- Bei bearbeitung einer Aufgabe, egal welcher Größenordnung, sollte anschließend immer committed werden, damit fehler früher entdeckt werden.

### Was hat gefehlt
- Frontend-Teile sind committed, aber es kam kein Pull Request. Dadurch gab es kein Review und keinen Merge, und die Tasks zählen zum zweiten Mal als nicht abgeschlossen.
- Der Abschluss der Backlogs passiert oft erst Mittwochabend, wodurch kaum Zeit für Reviews, das Zusammenführen oder für Test bleibt.
### Maßnahme
- **Was:** 
- **Wer:** 
- **Bis wann:** Sprint-Planung Sprint 4