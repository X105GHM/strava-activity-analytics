/*
=====================================================
  Autor:                 Danilo
  Erstellungsdatum:      25.11.2026
  Zuletzt bearbeitet:    25.11.2026
  Beschreibung:          Ordnet Messfeldern deutsche Anzeigenamen, Achsentitel und Einheiten zu.
  Datei:                 achsenbeschriftung.cpp
=====================================================
*/

#include <map>
#include <cctype>
#include <optional>
#include <string>
#include <string_view>

struct MesswertAnzeige
{
    std::string_view name;
    std::string_view einheit;
    double anzeigefaktor = 1.0;

    std::string achsentitel() const
    {
        std::string titel{name};
        if (!einheit.empty())
            titel.append(" (").append(einheit).append(")");
        return titel;
    }

    double anzeigewert(double rohwert) const
    {
        return rohwert * anzeigefaktor;
    }
};

struct KadenzAnzeige
{
    virtual ~KadenzAnzeige() = default;

    virtual std::optional<MesswertAnzeige> fuer(bool durchschnitt) const
    {
        return MesswertAnzeige{durchschnitt ? "Durchschnittliche Kadenz" : "Kadenz", "1/min"};
    }
};

struct RadKadenzAnzeige : KadenzAnzeige
{
    std::optional<MesswertAnzeige> fuer(bool durchschnitt) const override
    {
        return MesswertAnzeige{durchschnitt ? "Durchschnittliche Trittfrequenz" : "Trittfrequenz", "U/min"};
    }
};

struct LaufKadenzAnzeige : KadenzAnzeige
{
    std::optional<MesswertAnzeige> fuer(bool durchschnitt) const override
    {
        return MesswertAnzeige{durchschnitt ? "Durchschnittliche Laufkadenz" : "Laufkadenz", "1/min"};
    }
};

class Achsenbeschriftung
{
public:
    Achsenbeschriftung() = delete;

    static std::optional<MesswertAnzeige> fuer(std::string_view feld, std::string_view sport_type = {})
    {
        if (feld == "cadence" || feld == "average_cadence")
        {
            std::string sport;
            for (unsigned char zeichen : sport_type) if (std::isalnum(zeichen)) sport += static_cast<char>(std::tolower(zeichen));

            static const KadenzAnzeige allgemein;
            static const RadKadenzAnzeige rad;
            static const LaufKadenzAnzeige lauf;
            static const std::map<std::string_view, const KadenzAnzeige*> sportarten
            {
                {"ride", &rad}, {"virtualride", &rad}, {"ebikeride", &rad}, {"emountainbikeride", &rad},
                {"mountainbikeride", &rad}, {"gravelride", &rad}, {"roadbikeride", &rad}, {"handcycleride", &rad},
                {"run", &lauf}, {"trailrun", &lauf}, {"virtualrun", &lauf},
                {"swim", nullptr}, {"poolswim", nullptr}, {"openwaterswim", nullptr},
            };
            const auto treffer = sportarten.find(sport);
            const auto* anzeige = treffer == sportarten.end() ? &allgemein : treffer->second;
            if (!anzeige) return std::nullopt;
            return anzeige->fuer(feld == "average_cadence");
        }

        static const std::map<std::string_view, MesswertAnzeige> felder
        {
            {"distance_m", {"Distanz", "km", 0.001}},
            {"elapsed_seconds", {"Verstrichene Zeit", "min", 1.0 / 60}},
            {"elapsed_time_s", {"Verstrichene Zeit", "min", 1.0 / 60}},
            {"moving_time_s", {"Bewegungszeit", "min", 1.0 / 60}},
            {"heartrate_bpm", {"Herzfrequenz", "bpm"}},
            {"speed_m_s", {"Geschwindigkeit", "km/h", 3.6}},
            {"velocity_m_s", {"Geschwindigkeit", "km/h", 3.6}},
            {"velocity_smooth_m_s", {"Geglättete Geschwindigkeit", "km/h", 3.6}},
            {"speed_km_h", {"Geschwindigkeit", "km/h"}},
            {"pace_min_km", {"Pace", "min/km"}},
            {"pace_min_100m", {"Pace", "min/100 m"}},
            {"watts", {"Leistung", "W"}},
            {"watts_calc", {"Berechnete Leistung", "W"}},
            {"temperature_c", {"Temperatur", "°C"}},
            {"altitude_m", {"Höhe", "m"}},
            {"grade_percent", {"Steigung", "%"}},
            {"total_elevation_gain_m", {"Höhengewinn", "m"}},
            {"average_speed_m_s", {"Durchschnittsgeschwindigkeit", "km/h", 3.6}},
            {"average_speed_km_h", {"Durchschnittsgeschwindigkeit", "km/h"}},
            {"average_pace_min_km", {"Durchschnittspace", "min/km"}},
            {"average_pace_min_100m", {"Durchschnittspace", "min/100 m"}},
            {"average_heartrate", {"Durchschnittliche Herzfrequenz", "bpm"}},
            {"average_heartrate_bpm", {"Durchschnittliche Herzfrequenz", "bpm"}},
            {"average_watts", {"Durchschnittliche Leistung", "W"}},
        };
        const auto eintrag = felder.find(feld);
        if (eintrag == felder.end()) return std::nullopt;
        return eintrag->second;
    }
};
