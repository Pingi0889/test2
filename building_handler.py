# GEÄNDERTE DATEI: building_handler.py
class BuildingHandler:
    """
    Verarbeitet UI-Interaktionen aus dem "Lager"-Tab (Gebäude).
    Leitet Aktionen an den BuildingManager weiter und prüft Ressourcen/Arbeiter
    im 'game'-Objekt.
    """
    def __init__(self, game, ui_manager): # <-- GEÄNDERT
        self.game = game # StoneAgeIdle-Instanz
        self.ui_manager = ui_manager # <-- GEÄNDERT

    def set_ui_manager(self, ui_manager):
        """Injiziert den UI-Manager für Log-Ausgaben und UI-Updates."""
        self.ui_manager = ui_manager

    def on_upgrade_building(self, building_id):
        """Wird vom 'Erweitern'-Button aufgerufen."""
        data = self.game.building_manager.get_building_data(building_id)
        if not data:
            return
            
        kosten = data['upgrade_cost']
        
        # 1. Kosten prüfen
        if self.game.kann_kaufen(kosten):
            # 2. Bezahlen
            self.game.bezahle_kosten(kosten)
            
            # 3. Manager informieren (Logik ausführen)
            self.game.building_manager.upgrade_building(building_id)
            
            # 4. Log
            self.ui_manager.add_to_log(
                f"Gebäude erweitert: '{data['name']}' auf Level {data['level']}."
            )
            
            # 5. UI aktualisieren (wird durch game_loop -> update_labels gemacht)
            
        else:
            # 4. Log (Fehler)
            kosten_str = self.game.formatiere_kosten(kosten)
            self.ui_manager.add_to_log(
                f"Erweiterung von '{data['name']}' fehlgeschlagen. {kosten_str}"
            )

    def on_assign_worker(self, building_id):
        """Wird vom '+' Button aufgerufen."""
        data = self.game.building_manager.get_building_data(building_id)
        if not data:
            return
            
        # 1. Freie Arbeiter prüfen
        if self.game.stammesmitglieder_frei > 0:
            # 2. Platz im Gebäude prüfen
            if data['workers_assigned'] < data['workers_max']:
                # 3. Logik ausführen (Arbeiter transferieren)
                self.game.stammesmitglieder_frei -= 1
                self.game.building_manager.assign_worker(building_id)
                self.ui_manager.add_to_log(f"Arbeiter dem Gebäude '{data['name']}' zugewiesen.")
            else:
                self.ui_manager.add_to_log(f"'{data['name']}' ist bereits voll besetzt.")
        else:
            self.ui_manager.add_to_log("Keine freien Stammesmitglieder verfügbar.")

    def on_remove_worker(self, building_id):
        """Wird vom '-' Button aufgerufen."""
        data = self.game.building_manager.get_building_data(building_id)
        if not data:
            return
            
        # 1. Zugewiesene Arbeiter prüfen
        if data['workers_assigned'] > 0:
            # 2. Logik ausführen
            self.game.building_manager.remove_worker(building_id)
            self.game.stammesmitglieder_frei += 1
            self.ui_manager.add_to_log(f"Arbeiter von '{data['name']}' abgezogen.")
        else:
            self.ui_manager.add_to_log(f"In '{data['name']}' arbeiten keine Arbeiter.")
