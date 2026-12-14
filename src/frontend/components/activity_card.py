"""Karte für eine Aktivität in der Übersichtsliste."""

# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Karte für eine Aktivität in der Übersichtsliste.
#                          Zeigt Sportart, Datum, Distanz, Zeit, Puls und
#                          eine sportartabhängige Kennzahl (Pace/Tempo).
#   Datei:                 activity_card.py
# =====================================================

import streamlit as st

from src.Backend.helper.einheiten import formatiere_dauer, formatiere_pace, m_s_in_km_h, meter_in_kilometer
from src.Backend.modelle.datenmodell import Aktivitaet, LandAktivitaet, LaufAktivitaet, RadAktivitaet, SchwimmAktivitaet
from src.frontend.config.display_config import DisplayConfig


class ActivityCard:
    """Kurzansicht einer Aktivität mit Schaltfläche für die Detailauswahl."""

    def __init__(self, activity: Aktivitaet):
        self.activity = activity

    def _subtitle(self) -> str:

        a = self.activity
        start = a.start_date.astimezone()
        parts = [f"{DisplayConfig.WEEKDAYS[start.weekday()]}, {start:%d.%m. · %H:%M}"]

        if isinstance(a, LandAktivitaet) and a.total_elevation_gain_m > 0:
            parts.append(f"↗ {a.total_elevation_gain_m:.0f} m")
        if isinstance(a, RadAktivitaet) and a.average_watts is not None:
            parts.append(f"⚡ {a.average_watts:.0f} W")

        return " · ".join(parts)

    def _distance(self) -> str:

        a = self.activity
        if isinstance(a, SchwimmAktivitaet):
            return f"{a.distance_m:.0f} m"
        return f"{meter_in_kilometer(a.distance_m):.2f} km"

    def _main_metric(self) -> tuple[str, str]:

        a = self.activity

        if isinstance(a, LaufAktivitaet) and a.average_pace_min_km is not None:
            return "Ø Pace", f"{formatiere_pace(a.average_pace_min_km)} /km"
        if isinstance(a, RadAktivitaet):
            return "Ø Tempo", f"{a.average_speed_km_h:.1f} km/h"
        if isinstance(a, SchwimmAktivitaet) and a.average_pace_min_100m is not None:
            return "Ø Pace", f"{formatiere_pace(a.average_pace_min_100m)} /100m"

        return "Ø Tempo", f"{m_s_in_km_h(a.average_speed_m_s):.1f} km/h"

    def render(self) -> bool:
        """Zeigt die Karte und meldet, ob sie ausgewählt wurde."""
        a = self.activity

        with st.container(border=True):

            style = DisplayConfig.sport(a.sport_type)
            st.badge(style.name, icon=style.icon, color=style.color)
            st.subheader(a.name)
            st.caption(self._subtitle())
            # st.header(f"{a.name} - {a.start_date:%d.%m}")

            col1, col2, col3, col4 = st.columns(4)

            col1.caption("Distanz")
            col1.markdown(f"**{self._distance()}**")

            col2.caption("Bewegungszeit")
            col2.markdown(f"**{formatiere_dauer(a.moving_time_s) or '–'}**")

            col3.caption("Ø Puls")
            if a.average_heartrate_bpm is None:
                col3.markdown("**–**")
            else:
                col3.markdown(f"**{a.average_heartrate_bpm:.0f} bpm**")

            label, value = self._main_metric()
            col4.caption(label)
            col4.markdown(f"**{value}**")

            clicked = st.button("weitere Details anzeigen", key=f"btn_{a.activity_id}")
            return clicked
