/*
=====================================================
  Autor:                 Danilo
  Erstellungsdatum:      25.11.2026
  Zuletzt bearbeitet:    27.11.2026
  Beschreibung:          Rechnet Einheiten um und formatiert Dauer und Pace.
  Datei:                 einheiten.cpp
=====================================================
*/

#include <cmath>
#include <cstdint>
#include <iomanip>
#include <map>
#include <optional>
#include <sstream>
#include <string>
#include <string_view>

std::optional<double> zeit_umrechnen(std::optional<double> wert, std::string_view von, std::string_view nach)
{
    static const std::map<std::string_view, double> sekunden_pro_einheit
    {
        {"ms", 0.001}, {"s", 1.0}, {"min", 60.0}, {"h", 3600.0}
    };
    const double faktor = sekunden_pro_einheit.at(von) / sekunden_pro_einheit.at(nach);
    if (!wert) return std::nullopt;
    return *wert * faktor;
}

std::optional<double> m_s_in_km_h(std::optional<double> wert)
{
    if (!wert) return std::nullopt;
    return *wert * 3.6;
}

std::optional<double> km_h_in_m_s(std::optional<double> wert)
{
    if (!wert) return std::nullopt;
    return *wert / 3.6;
}

std::optional<double> meter_in_kilometer(std::optional<double> wert)
{
    if (!wert) return std::nullopt;
    return *wert / 1000;
}

std::optional<double> kilometer_in_meter(std::optional<double> wert)
{
    if (!wert) return std::nullopt;
    return *wert * 1000;
}

std::optional<double> watt_in_kilowatt(std::optional<double> wert)
{
    if (!wert) return std::nullopt;
    return *wert / 1000;
}

std::optional<double> kilowatt_in_watt(std::optional<double> wert)
{
    if (!wert) return std::nullopt;
    return *wert * 1000;
}

std::optional<double> kilojoule_in_wh(std::optional<double> wert)
{
    if (!wert) return std::nullopt;
    return *wert / 3.6;
}

std::optional<double> wh_in_kilojoule(std::optional<double> wert)
{
    if (!wert) return std::nullopt;
    return *wert * 3.6;
}

namespace
{
    std::optional<std::uint64_t> anzeigesekunden(double sekunden)
    {
        const double gerundet = std::round(sekunden);
        if (!std::isfinite(gerundet) || sekunden < 0 || gerundet >= 0x1p64)
            return std::nullopt;
        return static_cast<std::uint64_t>(gerundet);
    }
}

std::optional<std::string> formatiere_dauer(std::optional<double> sekunden)
{
    if (!sekunden) return std::nullopt;
    const auto dauer = anzeigesekunden(*sekunden);
    if (!dauer) return std::nullopt;

    std::ostringstream text;
    text << std::setfill('0') << std::setw(2) << *dauer / 3600
         << ':' << std::setw(2) << (*dauer / 60) % 60
         << ':' << std::setw(2) << *dauer % 60;
    return text.str();
}

std::optional<std::string> formatiere_pace(std::optional<double> dezimalminuten)
{
    if (!dezimalminuten || *dezimalminuten <= 0) return std::nullopt;
    const auto dauer = anzeigesekunden(*dezimalminuten * 60);
    if (!dauer) return std::nullopt;

    std::ostringstream text;
    text << *dauer / 60 << ':' << std::setfill('0') << std::setw(2) << *dauer % 60;
    return text.str();
}
