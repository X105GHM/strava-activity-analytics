
import sys
from pathlib import Path

# Fügt den Hauptordner des Projekts (2 Ebenen über Spike/Nils) zum Suchpfad hinzu
sys.path.append(str(Path(__file__).resolve().parents[2]))


from src.Backend.aktivitaeten_service import (
    lade_aktivitaet_mit_messpunkten,
    lade_aktivitaeten,
)

# 1. Die ersten Aktivitäten abrufen (standardmäßig die ersten 25)
aktivitaeten, next_offset, has_more = lade_aktivitaeten()

# 2. Eine Aktivität auswählen (z. B. die allererste aus der Liste)
# Falls du eine bestimmte ID hast, kannst du sie auch direkt übergeben, z.B.: lade_aktivitaet_mit_messpunkten(12345678)
ausgewaehlte_aktivitaet = aktivitaeten[0]

# 3. Vollständige Details und alle Messpunkte (Streams) für diese Aktivität laden
aktivitaet = lade_aktivitaet_mit_messpunkten(ausgewaehlte_aktivitaet)

# 4. Den Heartrate-Vektor (eine normale Python-Liste) aus den Messpunkten extrahieren
# Hinweis: 'if p.heartrate_bpm is not None' filtert leere Sensorwerte heraus
heartrate_data = [
    p.heartrate_bpm
    for p in aktivitaet.messpunkte
    if p.heartrate_bpm is not None
]



#Eingabe Parameter: 
# HFmaxExtern = Maximale Herzfrequenz von Außerhalb
# heartrate = Aktuelle Herzfrequenz

HFmaxExtern  

HFmax = 0

# Zonenzähler
 
GesamtZonen = 0
Z_Zone_1 = 0
Z_Zone_2 = 0   
Z_Zone_3 = 0
Z_Zone_4 = 0
Z_Zone_5 = 0
Z_Außerhalb_der_Zonen = 0

Prozent_Zone_1 = 0
Prozent_Zone_2 = 0
Prozent_Zone_3 = 0
Prozent_Zone_4 = 0
Prozent_Zone_5 = 0
Prozent_Außerhalb_der_Zonen = 0

Z_1_unten = [] 
Z_1_oben = [] 
Z_2_unten = [] 
Z_2_oben = [] 
Z_3_unten = [] 
Z_3_oben = [] 
Z_4_unten = []
Z_4_oben = [] 
Z_5_unten = [] 
Z_5_oben = [] 



# Abfrage ob HFmaxExtern vergeben wurde, wenn nicht wird HFmax auf 200 gesetzt.
if isinstance(HFmaxExtern, (int, float)):
    HFmax = HFmaxExtern
else:
    HFmax = 200

# While Funktion um die sekündlich neuen Werte zu verarbeiten, die in Ewert gespeichert werden.

# Element von heartrate.data 

x = 0
VektorLänge = 0

VektorLänge = len(heartrate.data)

while x < VektorLänge:
    
    if heartrate.data[x] > HFmax:
        heartrate.data[x] = HFmax

    # Zonen
    Zone_1 = (HFmax * 0.50 , HFmax * 0.60 )
    Zone_2 = (HFmax * 0.60 , HFmax * 0.70 )
    Zone_3 = (HFmax * 0.70 , HFmax * 0.80 )
    Zone_4 = (HFmax * 0.80 , HFmax * 0.90 ) 
    Zone_5 = (HFmax * 0.90 , HFmax)

 

    aktuelle_Zone = None 

 # Grenzen der Zonen

    Z_1_unten[x] = Zone_1[0]
    Z_1_oben[x] = Zone_1[1]
    Z_2_unten[x] = Zone_2[0]
    Z_2_oben[x] = Zone_2[1]
    Z_3_unten[x] = Zone_3[0]
    Z_3_oben[x] = Zone_3[1]
    Z_4_unten[x] = Zone_4[0]
    Z_4_oben[x] = Zone_4[1]
    Z_5_unten[x] = Zone_5[0]
    Z_5_oben[x] = Zone_5[1]


  # Zonenauswertung

    GesamtZonen += 1

    if Zone_1[0] <= heartrate.data[x] < Zone_1[1]:
            aktuelle_Zone = "Zone 1"
            Z_Zone_1 += 1

    elif Zone_2[0] <= heartrate.data[x] < Zone_2[1]:
            aktuelle_Zone = "Zone 2"
            Z_Zone_2 += 1

    elif Zone_3[0] <= heartrate.data[x] < Zone_3[1]:
            aktuelle_Zone = "Zone 3"
            Z_Zone_3 += 1

    elif Zone_4[0] <= heartrate.data[x] < Zone_4[1]:
            aktuelle_Zone = "Zone 4"
            Z_Zone_4 += 1

    elif Zone_5[0] <= heartrate.data[x] <= Zone_5[1]:
            aktuelle_Zone = "Zone 5"
            Z_Zone_5 += 1

    else:
            aktuelle_Zone = "Außerhalb der Zonen"
            Z_Außerhalb_der_Zonen += 1

    "Aktuelle_Zone_Auswertung"[x] = aktuelle_Zone




    # x für nächste schleife erhöhen
    x += 1


if GesamtZonen > 0:
    Prozent_Zone_1 = (Z_Zone_1 / GesamtZonen) * 100
    Prozent_Zone_2 = (Z_Zone_2 / GesamtZonen) * 100
    Prozent_Zone_3 = (Z_Zone_3 / GesamtZonen) * 100
    Prozent_Zone_4 = (Z_Zone_4 / GesamtZonen) * 100
    Prozent_Zone_5 = (Z_Zone_5 / GesamtZonen) * 100
    Prozent_Außerhalb_der_Zonen = (Z_Außerhalb_der_Zonen / GesamtZonen) * 100



#Rückgabe der Werte


Rückgabewerte = {
    "Aktuelle_Zone_Auswertung": [] ,
    "Grenzen der Zonen": {
        "Zone 1": {Z_1_unten: [], Z_1_oben: []},
        "Zone 2": {Z_2_unten: [], Z_2_oben: []},
        "Zone 3": {Z_3_unten: [], Z_3_oben: []},
        "Zone 4": {Z_4_unten: [], Z_4_oben: []},
        "Zone 5": {Z_5_unten: [], Z_5_oben: []},
    },
    "Prozentuale Verteilung der Zonen auf die Zeit": {
        "Zone 1": Prozent_Zone_1,
        "Zone 2": Prozent_Zone_2,
        "Zone 3": Prozent_Zone_3,
        "Zone 4": Prozent_Zone_4,
        "Zone 5": Prozent_Zone_5,
        "Außerhalb der Zonen": Prozent_Außerhalb_der_Zonen,
    }
}

















 # Rückgabewerte:
 # Aktuelle Zone 
 # Grenzen der Zonen 
 # Aktuelle Herzfreqeunz 
 # 
 # Geplant: 
 # Prozentuale Verteilung der Zonen auf die Zeit 

