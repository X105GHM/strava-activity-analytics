import streamlit as st
import pandas as pd #Zur einbindung der Daten mittels Panda wurde das Buch "Python für KI- und Daten-Projekte", sowie https://docs.python.org/3/library/pathlib.html herangezogne
from pathlib import Path

from src.application import APP
from src.frontend.components.overview import show_overview, overview_labels

from src.frontend.components.chart import show_chart

#Verbesserung durch KI 
#- st.button() ist nur beim Klick-Durchlauf True. Bei der nächsten Neuausführung ist es wieder False.
#- Der Auswahlbereich steht innerhalb von if (b and agree:). Sobald b (war hier für Klick Sie hier zuständig) 
#wieder False ist, wird der ganze Bereich nicht mehr angezeigt, auch wenn man gerade eine Option ausgewählt hat.
#Darum springt die App zurück. st.session_state merkt sich den Button-Klick über Neuausführungen hinweg.
csv_file = "data/activities/1_Testdatei_20661842262.csv"
df = pd.read_csv(csv_file)

st.title("Strava Activity Analytics")
if "show_overview" not in st.session_state:
    st.session_state.show_overview = False

agree = st.checkbox("Overview anzeigen")
button = st.button("Click here!")

if (agree and button):
    st.session_state.show_overview = True

# Vorläufige Beispieldaten zum Testen der Frontend-Anzeige.
# Später ersetzt du dieses Wörterbuch durch die Antwort des Backends.
overview_data = df.loc[0].to_dict()

if st.session_state.show_overview:
    choice = st.multiselect(
        "Wähle individuell deinen Overview",
        #Liste erleichtert die instandhaltung des Codes mein String hätte die instandhaltung erhöht
        list(overview_labels.keys()),
    )
    show_overview(choice,overview_data)




show_chart() 
pass 
#Eingabe fehlt noch, deshalb hier noch Leerzeichen