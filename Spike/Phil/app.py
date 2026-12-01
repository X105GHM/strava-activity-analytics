import sys
from pathlib import Path
# Hauptordner (2 Ebenen über dieser Datei) in den Suchpfad aufnehmen
sys.path.append(str(Path(__file__).resolve().parents[2]))

import html
import streamlit as st
from src.application import APP

st.set_page_config(page_title="Strava-Activity-Analytics 🏃‍♂️ ", layout="wide")

def ret(text):
    return html.escape(str(text))
# CSS = Veränderung das Aussehen einer Website
    # width: 100%;                                      => Anteil des Streamlitdecks
    # text-align: center;                               => Textausrichtung
    # font-size: 1em;                                   => Schriftgröße
    # color: #CC5500;                                   => Farbe wie dunkel Orange
    # padding: 8px;                                     => Innenabstand (Platz zwischen Rand und Inhalt)
    # margin-top: 100px;                                => 100 Pixel abstand zum letzten Text
    # border-top: 1px solid rgba(128, 128, 128, 0.25);  => graue Trennlinie

footer_html = f"""
<style>
.footer {{ 
    width: 100%;
    text-align: center;
    font-size: 1em;
    color: #CC5500;
    padding: 8px;
    margin-top: 100px;
    border-top: 1px solid rgba(128, 128, 128, 0.25);
}}

</style>
<div class="footer" title="{ret(APP.description)}">
    <b>{ret(APP.name)} v{ret(APP.version)}</b>
    · Developer: {ret(", ".join(APP.developers))}
    · Maintainer: {ret(", ".join(APP.maintainer))}
    · Tags: {ret(", ".join(APP.tags))}
</div> 
"""

#</div> Bereich
#class = "footer" weist dem Text, die Aussehensveränderungen von oben zu.

def startseite():
    st.title("Strava-Activity-Analytics 🏃‍♂️")
    st.write("Overview")

    st.markdown(footer_html, unsafe_allow_html=True)

seiten = st.navigation([
    st.Page(startseite,title="Overview")
])
seiten.run()