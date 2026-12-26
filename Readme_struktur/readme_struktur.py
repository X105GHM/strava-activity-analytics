# =====================================================
#   Autor:                 Phil
#   Erstellungsdatum:      26.12.2026
#   Zuletzt bearbeitet:    26.12.2026
#   Beschreibung:          Schreibt den Projektbaum zwischen die Marker in der README.md
#   Datei:                 readme_struktur.py
# =====================================================

"""
Durch den Aufruf eines Befehls wird der Projektbaum zwischen die Marker in der README.md 
geschrieben und somit sichergestellt, dass die aktuellste Variante des Projektbaums 
in der README.md enthalten ist.

KI-Hinweis: Dieser Code wurde mit Unterstützung von Claude erstellt.
"""

import subprocess
from pathlib import Path

START = "<!-- STRUKTUR:START -->"
ENDE = "<!-- STRUKTUR:ENDE -->"
MAX_DATEIEN = 10  # Ordner mit mehr Dateien zeigen nur die Anzahl
ROOT = Path(__file__).resolve().parent.parent  # Wurzelordner des Repos


def baum(knoten: dict, prefix: str = "") -> list[str]:
    ordner = sorted(k for k, v in knoten.items() if v)
    dateien = sorted(k for k, v in knoten.items() if not v)
    if len(dateien) > MAX_DATEIEN:
        dateien = [f"… ({len(dateien)} Dateien)"]
    eintraege = ordner + dateien

    zeilen = []
    for i, name in enumerate(eintraege):
        letzter = i == len(eintraege) - 1
        zweig = "└── " if letzter else "├── "
        zeilen.append(prefix + zweig + name + ("/" if name in ordner else ""))
        if name in ordner:
            zeilen += baum(knoten[name], prefix + ("    " if letzter else "│   "))
    return zeilen


def aktualisiere_readme() -> None:
    # alle Dateien, die Git nicht ignoriert
    ausgabe = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, capture_output=True, check=True,
    ).stdout.decode("utf-8")

    struktur: dict = {}
    for pfad in filter(None, ausgabe.split("\0")):
        if (ROOT / pfad).is_file():
            knoten = struktur
            for teil in pfad.split("/"):
                knoten = knoten.setdefault(teil, {})

    readme = ROOT / "README.md"
    inhalt = readme.read_text(encoding="utf-8")
    if START not in inhalt or ENDE not in inhalt:
        raise SystemExit("Marker fehlen in der README.md")

    davor, rest = inhalt.split(START, 1)
    danach = rest.split(ENDE, 1)[1]
    block = "\n".join([START, "```text", *baum(struktur), "```", ENDE])
    neu = davor + block + danach

    if neu == inhalt:
        print("README ist aktuell.")
    else:
        readme.write_text(neu, encoding="utf-8")
        print("README wurde aktualisiert.")


if __name__ == "__main__":
    aktualisiere_readme()