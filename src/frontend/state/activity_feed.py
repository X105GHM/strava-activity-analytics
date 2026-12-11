# =====================================================
#   Autor:                 Matthias
#   Erstellungsdatum:      11.12.2026
#   Zuletzt bearbeitet:    11.12.2026
#   Beschreibung:          Merkt sich die geladenen Aktivitäten, den
#                          Ladefortschritt (Offset) und die aktuell
#                          ausgewählte Aktivität über Neuausführungen hinweg.
#   Datei:                 activity_feed.py
# =====================================================


from src.Backend.modelle.datenmodell import Aktivitaet
from src.Backend.datenzugriff.aktivitaeten_service import lade_aktivitaeten



class ActivityFeed():
    def __init__(self,page_size: int = 10):
        self.page_size = page_size
        self.activities : list[Aktivitaet] = []
        self.next_offset = 0
        self.has_more = True
        self.selected: Aktivitaet | None = None

    def load_more(self):
        new_activities, next_offset, has_more = lade_aktivitaeten(offset=self.next_offset,limit=self.page_size)

        self.activities.extend(new_activities)
        self.next_offset = next_offset
        self.has_more = has_more