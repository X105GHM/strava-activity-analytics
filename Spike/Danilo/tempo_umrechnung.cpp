/*
=====================================================
  Autor:                 Danilo
  Erstellungsdatum:      25.11.2026
  Zuletzt bearbeitet:    25.11.2026
  Beschreibung:          Rechnet Geschwindigkeit und Pace um und ermittelt den Schnitt aus Strecke und Zeit.
  Datei:                 tempo_umrechnung.cpp
=====================================================
*/

#include <cmath>
#include <optional>

class TempoUmrechnung
{
public:
    TempoUmrechnung() = delete;

    static std::optional<double> m_s_in_km_h(double speed_m_s)
    {
        return gueltiger_wert(speed_m_s * 3.6);
    }

    static std::optional<double> km_h_in_m_s(double speed_km_h)
    {
        if (!std::isfinite(speed_km_h) || speed_km_h < 0) return std::nullopt;
        return speed_km_h / 3.6;
    }

    static std::optional<double> m_s_in_min_km(double speed_m_s, bool moving = true)
    {
        if (!moving) return std::nullopt;
        return tempo_kehrwert(speed_m_s, 1000.0);
    }

    static std::optional<double> m_s_in_min_100m(double speed_m_s, bool moving = true)
    {
        if (!moving) return std::nullopt;
        return tempo_kehrwert(speed_m_s, 100.0);
    }

    static std::optional<double> min_km_in_m_s(double pace_min_km)
    {
        return tempo_kehrwert(pace_min_km, 1000.0);
    }

    static std::optional<double> min_100m_in_m_s(double pace_min_100m)
    {
        return tempo_kehrwert(pace_min_100m, 100.0);
    }

    static std::optional<double> m_s_aus_strecke_zeit(double distance_m, double duration_s)
    {
        if (!std::isfinite(distance_m) || distance_m < 0 || !std::isfinite(duration_s) || duration_s <= 0)
            return std::nullopt;
        return gueltiger_wert(distance_m / duration_s);
    }

private:
    static std::optional<double> gueltiger_wert(double wert)
    {
        if (!std::isfinite(wert) || wert < 0) return std::nullopt;
        return wert;
    }

    static std::optional<double> tempo_kehrwert(double wert, double bezugsstrecke_m)
    {
        if (!std::isfinite(wert) || wert <= 0) return std::nullopt;
        return gueltiger_wert((bezugsstrecke_m / 60.0) / wert);
    }
};
