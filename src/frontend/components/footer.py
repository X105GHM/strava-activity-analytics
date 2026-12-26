# =====================================================
#   Autor:                 phil
#   Erstellungsdatum:      26.12.2026
#   Zuletzt bearbeitet:    26.12.2026
#   Beschreibung:          Fußzeile zur Darstellung der wichtigsten Informationen in Streamlit
#   Datei:                 footer.py
# =====================================================
"""Fußzeile der App - übernommen aus Spike/Phil/app.py (Phil)
Wurde mit Hilfe von Herrn Wilds Beispiel, sowie KI (Claude) erstellt."""

import html

import streamlit as st

from src.application import APP


def _escape(text) -> str:
    """Wandelt Sonderzeichen (<, >, & ...) um, damit sie nicht als HTML interpretiert werden."""
    return html.escape(str(text))


# CSS = Veränderung das Aussehen einer Website
    # width: 100%;                                      => Anteil des Streamlitdecks
    # text-align: center;                               => Textausrichtung
    # font-size: 1em;                                   => Schriftgröße
    # color: #CC5500;                                   => Farbe wie dunkel Orange
    # padding: 8px;                                     => Innenabstand (Platz zwischen Rand und Inhalt)
    # margin-top: 100px;                                => 100 Pixel abstand zum letzten Text
    # border-top: 1px solid rgba(128, 128, 128, 0.25);  => graue Trennlinie
FOOTER_CSS = """
<style>
.footer {
    width: 100%;
    text-align: center;
    font-size: 1em;
    color: #CC5500;
    padding: 8px;
    margin-top: 100px;
    border-top: 1px solid rgba(128, 128, 128, 0.25);
}
</style>
"""


def show_footer() -> None:
    """Zeichnet die Fußzeile mit Name, Version, Entwicklern und Tags der App."""
    # <div> = Bereich; class="footer" weist dem Text die Aussehensveränderungen von oben zu.
    footer_html = f"""
{FOOTER_CSS}
<div class="footer" title="{_escape(APP.description)}">
    <b>{_escape(APP.name)} v{_escape(APP.version)}</b>
    · Developer: {_escape(", ".join(APP.developers))}
    · Maintainer: {_escape(", ".join(APP.maintainer))}
    · Tags: {_escape(", ".join(APP.tags))}
</div>
"""
    st.markdown(footer_html, unsafe_allow_html=True)
