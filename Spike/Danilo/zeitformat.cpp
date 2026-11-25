/*
=====================================================
  Autor:                 Danilo
  Erstellungsdatum:      25.11.2026
  Zuletzt bearbeitet:    25.11.2026
  Beschreibung:          Formatiert eine Aktivitätsdauer in Sekunden als hh:mm:ss.
  Datei:                 zeitformat.cpp
=====================================================
*/

#include <iomanip>
#include <optional>
#include <sstream>
#include <string>

class Zeitformat
{
public:
    Zeitformat() = delete;

    static std::optional<std::string> hh_mm_ss(std::optional<int> sekunden)
    {
        if (!sekunden || *sekunden < 0) return std::nullopt;

        const int dauer = *sekunden;
        std::ostringstream text;
        text << std::setfill('0') << std::setw(2) << dauer / 3600
             << ':' << std::setw(2) << (dauer / 60) % 60
             << ':' << std::setw(2) << dauer % 60;
        return text.str();
    }
};
