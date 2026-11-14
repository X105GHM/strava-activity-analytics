/*
=====================================================
  Autor:                 Danilo
  Erstellungsdatum:      03.11.2026
  Zuletzt bearbeitet:    12.11.2026
  Beschreibung:          C++-Entwurf des Strava-Datenmodells mit Vererbung und Messpunkten.
  Datei:                 datenmodell_entwurf.cpp
=====================================================
*/


#pragma once

#include <chrono>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>


// ==========================================
// Messpunkte
// ==========================================

struct Messpunkt 
{
    std::int64_t activity_id{};
    int point_index{};
    std::chrono::system_clock::time_point time{};
    int elapsed_seconds{};
    double distance_m{};
    std::optional<int> heartrate_bpm;
    double speed_m_s{};
    double velocity_smooth_m_s{};
    bool moving{};
    std::optional<double> latitude;
    std::optional<double> longitude;
    std::optional<int> temperature_c;

    virtual ~Messpunkt() = default;
};

struct LandMesspunkt : Messpunkt 
{
    std::optional<double> grade_percent;
    std::optional<double> altitude_m;
    std::optional<int> watts;
    std::optional<int> watts_calc;
    std::optional<int> cadence;
};

struct RadMesspunkt : LandMesspunkt
{
    double speed_km_h() const { return speed_m_s * 3.6; }
};

struct LaufMesspunkt : LandMesspunkt
{
    std::optional<double> pace_min_km() const
    {
        if (!moving || speed_m_s <= 0) return std::nullopt;
        return 1000 / speed_m_s / 60;
    }
};

struct SchwimmMesspunkt : Messpunkt
{
    std::optional<double> pace_min_100m() const
    {
        if (!moving || speed_m_s <= 0) return std::nullopt;
        return 100 / speed_m_s / 60;
    }
};

struct Zwischenzeit
{
    std::int64_t section_index{};
    double distance_m{};
    double elapsed_time_s{}; // Einschließlich Pausen.

    double pace_min_km() const
    {
        return elapsed_time_s / 60 / (distance_m / 1000);
    }

    double pace_min_100m() const
    {
        return elapsed_time_s / 60 / (distance_m / 100);
    }
};


// ==========================================
// Aktivitäten
// ==========================================

struct Aktivitaet 
{
    std::int64_t activity_id{};
    std::int64_t athlete_id{};
    std::string name;
    std::string sport_type;
    std::chrono::system_clock::time_point start_date{};
    std::string timezone;

    double distance_m{};
    int moving_time_s{};
    int elapsed_time_s{};
    double total_elevation_gain_m{};

    double average_speed_m_s{};
    double max_speed_m_s{};
    std::optional<double> average_heartrate_bpm;
    std::optional<double> max_heartrate_bpm;
    std::optional<double> calories;
    std::optional<double> average_temp_c;

    std::vector<std::unique_ptr<Messpunkt>> messpunkte;

    virtual ~Aktivitaet() = default;

    std::optional<int> pause_time_s() const
    {
        if (moving_time_s < 0 || elapsed_time_s < moving_time_s)
            return std::nullopt;
        return elapsed_time_s - moving_time_s;
    }

    std::optional<double> pause_percent() const
    {
        const auto pause = pause_time_s();
        if (elapsed_time_s <= 0 || !pause) return std::nullopt;
        return static_cast<double>(*pause) / elapsed_time_s * 100;
    }

protected:
    std::vector<Zwischenzeit> zwischenzeiten(double section_distance_m) const
    {
        std::vector<const Messpunkt*> points;
        for (const auto& point : messpunkte)
        {
            if (!point) return {};
            points.push_back(point.get());
        }
        std::sort(points.begin(), points.end(), [](const auto* left, const auto* right) 
        {
            return left->point_index < right->point_index;
        });

        std::map<std::int64_t, double> boundaries;
        const Messpunkt* previous = nullptr;
        for (const auto* point : points)
        {
            // Obergrenze schützt auch Konvertierung der Abschnittsnummer.
            const double section = point->distance_m / section_distance_m;
            if (!std::isfinite(point->distance_m) || point->distance_m < 0
                || point->elapsed_seconds < 0
                || section >= static_cast<double>(INT64_MAX))
                return {};
            if (previous)
            {
                const double distance = point->distance_m - previous->distance_m;
                const double duration = static_cast<double>(point->elapsed_seconds)
                                        - previous->elapsed_seconds;
                if (distance < 0 || duration < 0
                    || point->point_index == previous->point_index
                    || (distance > 0 && duration == 0))
                    return {};
                if (distance > 0 && distance <= section_distance_m)
                {
                    const auto first = static_cast<std::int64_t>(previous->distance_m / section_distance_m) + 1;
                    const auto last = static_cast<std::int64_t>(section);
                    for (auto index = first; index <= last; ++index)
                    {
                        const double fraction = (index * section_distance_m - previous->distance_m) / distance;
                        boundaries[index] = previous->elapsed_seconds + fraction * duration;
                    }
                }
            }
            // Bei Stillstand an einer Grenze gilt erste Ankunftszeit
            if (std::fmod(point->distance_m, section_distance_m) == 0)
                boundaries.emplace(static_cast<std::int64_t>(section), point->elapsed_seconds);
            previous = point;
        }

        std::vector<Zwischenzeit> result;
        for (const auto& [index, time] : boundaries)
        {
            const auto start = boundaries.find(index - 1);
            if (index > 0 && start != boundaries.end())
            result.push_back({index, section_distance_m, time - start->second});
        }
        return result;
    }
};

struct LandAktivitaet : Aktivitaet 
{
    std::optional<double> elev_high_m;
    std::optional<double> elev_low_m;

    std::optional<double> average_cadence;

    std::optional<double> average_watts;
    std::optional<double> max_watts;
    std::optional<double> weighted_average_watts;
    std::optional<double> kilojoules;
    std::optional<bool> device_watts;

    std::optional<double> elevation_gain_m_per_km() const
    {
        if (distance_m <= 0 || total_elevation_gain_m < 0) return std::nullopt;
        return total_elevation_gain_m / (distance_m / 1000);
    }
};

struct RadAktivitaet : LandAktivitaet
{
    double average_speed_km_h() const { return average_speed_m_s * 3.6; }
    double max_speed_km_h() const { return max_speed_m_s * 3.6; }
};

struct LaufAktivitaet : LandAktivitaet
{
    std::optional<double> average_pace_min_km() const
    {
        if (distance_m <= 0 || moving_time_s <= 0) return std::nullopt;
        return moving_time_s / 60.0 / (distance_m / 1000);
    }

    std::vector<Zwischenzeit> kilometer_zwischenzeiten() const
    {
        return zwischenzeiten(1000);
    }
};

struct SchwimmAktivitaet : Aktivitaet
{
    std::optional<double> average_pace_min_100m() const
    {
        if (distance_m <= 0 || moving_time_s <= 0) return std::nullopt;
        return moving_time_s / 60.0 / (distance_m / 100);
    }

    std::vector<Zwischenzeit> zwischenzeiten_100m() const
    {
        return zwischenzeiten(100);
    }
};
