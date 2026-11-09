x=42 #keine Typdeklaration nötig

#Strings
s1 = "Hallo"
s2= """Mehrzeiliger text
     so
     toll"""
print (f"{s1} (laenge{len(s1)})") #f-Strings bedeutet :Schau in den Text ("...") bei {} nicht buchstaben sondern Wert ausgeben 

print (s1[0]) #estes zeichen
print (s1[-1]) #letztes zeichen
print(s1[1:4]) #von 1 bis 4 (4 nicht mitgerechnet)

#Boolean
is_active = True # immer GROß
""" == ungleich is (Zuweisungsoperator) 
== vergleicht nur den inhalt
is prüft genau die speicheradresse
"""

# Listen und Tupel 
array = [1,2,3,4,5] #Liste: veränderlich
tup = (1,2,3,4,5) #Tupel: unveränderlich
#Tupel entpacken
pt = (2,90)
distance,angle = pt 
print (distance,angle)
#Listen berarbeiten 
l = [1,2,3]
l.append(4) #hinzufügen
l.pop() #entfernd & liefert das letzte element
l.remove(2) #entfernt das erste element mit dem wert 2
del l[0] #entfernt das element an index 0
l.index(3) # postioin eines weertes finden 


#Listen von listen
img = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9]
]
img[1][2] #6


#Dictoinarys 
quelle = {"name":"Leo","alter":42} # {} bedeutet dictionary "schlüssel:wert"
print(quelle["name"]) # Leo
print(quelle.get("groeße","nicht vorhanden")) # nicht vorhanden
quelle["alter"] = 43 #wert ändern
print("name" in quelle) #True


#Sets => Dictionary ohne : (: für Key-Value-Paare) jeder Wert nur einmal 
quellen_typen = {"Wetter","Luftdruck","Wind"}
quellen_typen.add("Temp") #hinzufügen
quellen_typen.discard("Wind") #entfernen 
print("Wind" in quellen_typen) #False 
print (len(quellen_typen)) #3


#if/elif/else
x = 55
y=50 
if x>y:
    print("x ist größer als y") # EINRÜCKUNG
elif x==y:
    print("x ist gleich y")
else:
    print("x ist kleiner als y")

#Schleifen for & while
for quellen_typ in ["Wetter","Luftdruck","Wind"]: # for geht schrittweise duch jedes element 
    print(quellen_typ)
i=1
product = 1
while i<=5: # while läuft bis Bedingung endet
    product *= i
    i += 1
print(product) 


#Funktionen
def mittelwert(werte,stellen=1):
    """Berechnet den Mittelwert einer Liste von Zahlen.
    Optional kann die Anzahl der Nachkommastellen angegeben werden."""
    return round(sum(werte)/len(werte),stellen) # Nachkommastellen wegen round und stellen=1 Standartwert falls kein Wert übergeben wird


