class Application:
    """Information des Projekts -- Pflicht für alle Teams."""
    def __init__(self, name, version, description, developers,
                maintainer, tags):
        self.name = name
        self.version = version
        self.description = description
        self.developers = developers # Liste mit allen Teammitgliedern
        self.maintainer = maintainer # Ansprechperson für das Review
        self.tags = tags # Stichworte: Themen, Frameworks
    def status(self):
        """Information als Text, z. B. für das Review."""
        return (f"{self.name} {self.version}: {self.description}\n"
                f"Team: {', '.join(self.developers)} "
                f"(Maintainer:{', '.join(self.maintainer)}\n"
                f"Tags: {', '.join(self.tags)}")



APP = Application(
name="Sport App",
version="0.2.0",
description="Die Daten wurden mittels CSV-Datei bereitgestellt, ausgewertet und dargestellt werden sie mit Streamlit. "
            "Die App zeigt z. B. Herzfrequenz, Kalorienverbrauch, Geschwindigkeit und Höhenmeter je Aktivität und je Streckenabschnitt.",

developers=["Danilo.Gebhard", "Moritz.Hörberg","Nils.Nägele",
            "Leopold.Herzog","Matthias.Lell","Phil.Bitter"],
maintainer=["Daniel.Wild", "Phil.Bitter"],
tags=["streamlit", "strava", "csv", "datenanalyse", "python"],)