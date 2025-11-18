# GEÄNDERTE DATEI: building_manager.py

class BuildingManager:
    """
    Verwaltet die Daten und den Zustand aller Gebäude im Lager.
    Diese Klasse enthält die Definitionen, was Gebäude tun, was sie kosten
    und wie sie aufgerüstet werden.
    """
    
    # NEU: Nahrungsverbrauch-Konstante (analog zu main.py)
    NAHRUNG_VERBRAUCH_ARBEITER_SEC = 0.1
    
    def __init__(self):
        self.buildings = {
            'lagerfeuer': {
                'name': "Lagerfeuer",
                'description': ("Spendet Wärme, Licht und ein Gefühl der Sicherheit. "
                                "Dient als zentraler Treffpunkt des Stammes."),
                'level': 1,
                'image_file': 'lagerfeuer.png', # NEU
                'workers_assigned': 0,
                'workers_max': 5,
                'bonuses': "Schutz vor Kälte (passiv), leichte Moralsteigerung.",
                'risks': "Kann bei Unachtsamkeit erlöschen oder Funken sprühen.",
                'upkeep': "1 Ast pro Minute (Dummy)", # Dummy-Text
                'upgrade_cost': {'aeste': 50, 'stein': 20},
                'upgrade_description': "Vergrößern (Mehr Wärme, höhere Moral)"
            },
            'einfache_werkbank': {
                'name': "Einfache Werkbank",
                'description': ("Ein flacher Stein und einige Holzstämme, "
                                "die als Arbeitsfläche für die Herstellung von Werkzeugen dienen."),
                'level': 1,
                'image_file': 'werkbank.png', # NEU
                'workers_assigned': 0,
                'workers_max': 3,
                'bonuses': "Ermöglicht Zuweisung von 'Handwerkern' (Dummy).",
                'risks': "Arbeiter können sich an scharfen Steinen verletzen.",
                'upkeep': "Keiner",
                'upgrade_cost': {'aeste': 100, 'stein': 100},
                'upgrade_description': "Überdachen (Schutz vor Regen)"
            },
            # HIER KÖNNEN ZUKÜNFTIG VIELE WEITERE GEBÄUDE HINZUGEFÜGT WERDEN
        }

    def get_building_data(self, building_id):
        """Gibt die Daten für ein bestimmtes Gebäude zurück."""
        return self.buildings.get(building_id)

    def get_all_building_ids(self):
        """Gibt eine Liste aller Gebäude-IDs in der Reihenfolge der Definition zurück."""
        return list(self.buildings.keys())

    def upgrade_building(self, building_id):
        """
        Führt ein Upgrade für ein Gebäude durch (Dummy-Logik).
        Erhöht das Level und die Kosten für das nächste Upgrade.
        """
        if building_id in self.buildings:
            building = self.buildings[building_id]
            building['level'] += 1
            
            # Dummy-Logik: Upgrade-Kosten verdoppeln
            new_cost = {}
            for res, amount in building['upgrade_cost'].items():
                new_cost[res] = int(amount * 2)
            building['upgrade_cost'] = new_cost
            
            building['upgrade_description'] = f"Weiter ausbauen (Level {building['level'] + 1})"
            
            # Dummy-Logik: Max. Arbeiter erhöhen
            building['workers_max'] += 1
            
            print(f"BuildingManager: '{building['name']}' wurde auf Level {building['level']} erweitert.")
            return True
        return False

    def assign_worker(self, building_id):
        """Weist einem Gebäude einen Arbeiter zu (Dummy-Logik)."""
        if building_id in self.buildings:
            building = self.buildings[building_id]
            if building['workers_assigned'] < building['workers_max']:
                building['workers_assigned'] += 1
                print(f"BuildingManager: Arbeiter zu '{building['name']}' zugewiesen.")
                return True
        return False

    def remove_worker(self, building_id):
        """Entfernt einen Arbeiter von einem Gebäude (Dummy-Logik)."""
        if building_id in self.buildings:
            building = self.buildings[building_id]
            if building['workers_assigned'] > 0:
                building['workers_assigned'] -= 1
                print(f"BuildingManager: Arbeiter von '{building['name']}' entfernt.")
                return True
        return False

    # --- NEUE HELFER-METHODEN (für main.py) ---

    def get_total_workers(self):
        """
        Gibt die Gesamtzahl aller in Gebäuden zugewiesenen Arbeiter zurück.
        (Aufgerufen von main.py für die Gesamtbevölkerungs-Berechnung)
        """
        return sum(b['workers_assigned'] for b in self.buildings.values())

    def get_all_assigned_workers_by_building(self):
        """
        Gibt ein Dict zurück, das die Arbeiter pro Gebäude auflistet.
        (Aufgerufen von main.py für die Hunger-Logik)
        Format: {'lagerfeuer': 2, 'einfache_werkbank': 0}
        """
        return {building_id: data['workers_assigned'] 
                for building_id, data in self.buildings.items()}

    def get_total_nahrungsverbrauch_sec(self):
        """
        Berechnet den gesamten Nahrungsverbrauch aller Arbeiter in Gebäuden.
        (Aufgerufen von main.py für die Hunger-Logik)
        """
        total_workers = self.get_total_workers()
        return total_workers * self.NAHRUNG_VERBRAUCH_ARBEITER_SEC
