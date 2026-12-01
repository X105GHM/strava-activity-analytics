/*
=====================================================
  Autor:                 Danilo
  Erstellungsdatum:      25.11.2026
  Zuletzt bearbeitet:    27.11.2026
  Beschreibung:          Ordnet Modellattributen deutsche Feldtitel und Einheiten zu.
  Datei:                 felddefinitionen.cpp
=====================================================
*/

#include "datenmodell_entwurf.cpp"

#include <map>
#include <string>
#include <string_view>
#include <type_traits>

struct Felddefinition
{
    std::string_view name;
    std::string_view einheit; // Leer bei Feldern ohne Einheit.
};

const std::map<std::string_view, Felddefinition> FELDER
{
    {"activity_id", {"Aktivitäts-ID", ""}},
    {"athlete_id", {"Athleten-ID", ""}},
    {"name", {"Aktivitätsname", ""}},
    {"sport_type", {"Sportart", ""}},
    {"start_date", {"Startzeit", ""}},
    {"timezone", {"Zeitzone", ""}},
    {"point_index", {"Messpunktindex", ""}},
    {"section_index", {"Abschnittsnummer", ""}},
    {"time", {"Zeitpunkt", ""}},
    {"elapsed_seconds", {"Verstrichene Zeit", "s"}},
    {"elapsed_time_s", {"Gesamtzeit", "s"}},
    {"moving_time_s", {"Bewegungszeit", "s"}},
    {"pause_time_s", {"Pausenzeit", "s"}},
    {"pause_percent", {"Pausenanteil", "%"}},
    {"distance_m", {"Distanz", "m"}},
    {"speed_m_s", {"Geschwindigkeit", "m/s"}},
    {"velocity_smooth_m_s", {"Geglättete Geschwindigkeit", "m/s"}},
    {"speed_km_h", {"Geschwindigkeit", "km/h"}},
    {"average_speed_m_s", {"Durchschnittsgeschwindigkeit", "m/s"}},
    {"average_speed_km_h", {"Durchschnittsgeschwindigkeit", "km/h"}},
    {"max_speed_m_s", {"Höchstgeschwindigkeit", "m/s"}},
    {"max_speed_km_h", {"Höchstgeschwindigkeit", "km/h"}},
    {"pace_min_km", {"Pace", "min/km"}},
    {"pace_min_100m", {"Pace", "min/100 m"}},
    {"average_pace_min_km", {"Durchschnittspace", "min/km"}},
    {"average_pace_min_100m", {"Durchschnittspace", "min/100 m"}},
    {"moving", {"In Bewegung", ""}},
    {"latitude", {"Breitengrad", "°"}},
    {"longitude", {"Längengrad", "°"}},
    {"temperature_c", {"Temperatur", "°C"}},
    {"average_temp_c", {"Durchschnittstemperatur", "°C"}},
    {"grade_percent", {"Steigung", "%"}},
    {"altitude_m", {"Höhe", "m"}},
    {"elev_high_m", {"Höchster Punkt", "m"}},
    {"elev_low_m", {"Tiefster Punkt", "m"}},
    {"total_elevation_gain_m", {"Höhengewinn", "m"}},
    {"elevation_gain_m_per_km", {"Höhengewinn pro Kilometer", "m/km"}},
    {"heartrate_bpm", {"Herzfrequenz", "bpm"}},
    {"average_heartrate_bpm", {"Durchschnittliche Herzfrequenz", "bpm"}},
    {"max_heartrate_bpm", {"Maximale Herzfrequenz", "bpm"}},
    {"cadence", {"Kadenz", "1/min"}},
    {"average_cadence", {"Durchschnittliche Kadenz", "1/min"}},
    {"watts", {"Leistung", "W"}},
    {"watts_calc", {"Berechnete Leistung", "W"}},
    {"average_watts", {"Durchschnittsleistung", "W"}},
    {"max_watts", {"Maximale Leistung", "W"}},
    {"weighted_average_watts", {"Gewichtete Durchschnittsleistung", "W"}},
    {"device_watts", {"Leistung per Sensor gemessen", ""}},
    {"kilojoules", {"Arbeit", "kJ"}},
    {"calories", {"Kalorienverbrauch", "kcal"}},
    {"messpunkte", {"Messpunkte", ""}},
    {"kilometer_zwischenzeiten", {"Kilometerzwischenzeiten", ""}},
    {"zwischenzeiten_100m", {"100-Meter-Zwischenzeiten", ""}},
};

std::string feldtitel(std::string_view attribut)
{
    const auto feld = FELDER.find(attribut);
    if (feld == FELDER.end()) return std::string(attribut);

    const auto [name, einheit] = feld->second;
    std::string titel{name};
    if (!einheit.empty()) titel.append(" [").append(einheit).append("]");
    return titel;
}

template<typename Modell>
std::string feldtitel(std::string_view attribut, const Modell& objekt)
{
    if (attribut == "cadence" || attribut == "average_cadence")
    {
        if constexpr (std::is_polymorphic_v<Modell>)
        {
            if (dynamic_cast<const RadAktivitaet*>(&objekt) || dynamic_cast<const RadMesspunkt*>(&objekt))
                return attribut == "cadence" ? "Trittfrequenz [U/min]" : "Durchschnittliche Trittfrequenz [U/min]";
            if (dynamic_cast<const LaufAktivitaet*>(&objekt) || dynamic_cast<const LaufMesspunkt*>(&objekt))
                return attribut == "cadence" ? "Laufkadenz [1/min]" : "Durchschnittliche Laufkadenz [1/min]";
        }
    }
    return feldtitel(attribut);
}
