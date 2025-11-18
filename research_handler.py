# DATEI: research_handler.py
# GEÄNDERTE DATEI: research_handler.py
import random
from research_manager import ResearchManager
from event_window import EventWindow 

class ResearchHandler:
    def __init__(self, game, ui_manager): 
        self.game = game 
        self.ui_manager = ui_manager 

    def set_ui_manager(self, ui_manager):
        """Injiziert den UI-Manager."""
        self.ui_manager = ui_manager

    def on_start_research(self, research_id):
        """Callback vom ResearchTab, um eine Forschung zu starten."""
        game = self.game
        
        if game.current_research_project is not None:
            self.ui_manager.add_to_log(f"Fehler: Forschung '{game.current_research_project['id']}' läuft bereits.")
            return

        details = game.research_manager.get_research_details(research_id)
        if not details:
            self.ui_manager.add_to_log("Fehler: Forschung nicht gefunden.")
            return

        # 1. Voraussetzungen prüfen
        if not game.research_manager.check_prerequisites(research_id):
            self.ui_manager.add_to_log(f"Fehler: Voraussetzungen für '{details['name']}' nicht erfüllt.")
            return
            
        # 2. Kosten prüfen
        if not game.kann_kaufen(details['cost']):
            self.ui_manager.add_to_log(f"Fehler: Nicht genug Ressourcen für '{details['name']}'.")
            return
            
        # 3. Arbeiter prüfen
        if details['worker_cost'] > game.unassigned_forscher:
            self.ui_manager.add_to_log(f"Fehler: Nicht genug freie Forscher für '{details['name']}'.")
            return
            
        # 4. Alles OK -> Forschung starten
        game.bezahle_kosten(details['cost'])
        game.unassigned_forscher -= details['worker_cost']
        game.research_manager.start_research(research_id)
        
        game.current_research_project = {
            'id': research_id,
            'name': details['name'],
            'time_elapsed': 0,
            'duration': details['duration_sec'],
            'workers': details['worker_cost']
        }
        
        self.ui_manager.add_to_log(f"Forschung gestartet: {details['name']}.")
        
        # UI aktualisieren (Jetzt über den Tab)
        self.ui_manager.research_tab.update()

    def update_active_research(self, tick_rate_s):
        """Wird vom game_loop aufgerufen, um die laufende Forschung zu verwalten."""
        game = self.game
        
        if game.current_research_project:
            proj = game.current_research_project
            
            # Rate von 50% (bei 0%) bis 100% (bei 100%)
            effizienz_bonus = 0.5 + (game.sozialer_zusammenhalt_percent / 200.0)
            effektiver_tick = tick_rate_s * effizienz_bonus
            
            proj['time_elapsed'] += effektiver_tick
            
            # Status im Forschungs-Tab aktualisieren (passiert eh im UI-Loop, aber hier für Feedback)
            # self.ui_manager.research_tab.update() # Optional, da UI Loop es eh macht
            
            if proj['time_elapsed'] >= proj['duration']:
                # Forschung abgeschlossen
                game.research_manager.complete_research(proj['id'])
                self.ui_manager.add_to_log(f"Forschung abgeschlossen: {proj['name']}!")
                # Arbeiter freigeben
                game.unassigned_forscher += proj['workers']
                game.current_research_project = None
                
                # Tab aktualisieren
                self.ui_manager.research_tab.update()

    # --- Forschungs-Trigger ---
    def check_research_trigger(self, trigger_type, **kwargs):
        """
        Prüft, ob ein "Geistesblitz" ausgelöst werden soll.
        """
        game = self.game

        if game.selection_mode is not None:
            return

        if trigger_type == 'on_resource_delivered':
            resource = kwargs.get('resource_type')
            
            if resource == 'wood' and game.research_manager.is_locked('lagerfeuer'):
                research_id = 'lagerfeuer'
                chance = 0.05 
                chance *= (game.sozialer_zusammenhalt_percent / 100.0)
                
                if random.random() < chance:
                    self._trigger_geistesblitz_event(research_id)

            elif resource == 'stone' and game.research_manager.is_locked('steinwerkzeuge'):
                research_id = 'steinwerkzeuge'
                chance = 0.05 
                chance *= (game.sozialer_zusammenhalt_percent / 100.0)
                
                if random.random() < chance:
                    self._trigger_geistesblitz_event(research_id)


    def _trigger_geistesblitz_event(self, research_id):
        """Hilfsfunktion: Löst das Event-Fenster aus."""
        game = self.game
        
        game.selection_mode = "geistesblitz" 

        event_text, options = game.research_manager.get_geistesblitz_event_data(research_id)
        if event_text is None:
            game.selection_mode = None 
            return 

        EventWindow(
            game.root, 
            "Geistesblitz!",
            event_text,
            options,
            lambda result: self.on_geistesblitz_result(result, research_id) 
        )

    def on_geistesblitz_result(self, result, research_id):
        """Verarbeitet das Ergebnis des "Geistesblitz"-Events."""
        game = self.game
        game.selection_mode = None 
        
        if result == ResearchManager.SUCCESS: 
            game.research_manager.unlock_research(research_id)
            research_name = game.research_manager.research_data[research_id]['name']
            self.ui_manager.add_to_log(f"Geistesblitz! Die Forschung '{research_name}' ist jetzt verfügbar.")
            # Aktualisiere den Forschungstab
            self.ui_manager.research_tab.update()
        else: 
            self.ui_manager.add_to_log("Die Idee war eine Sackgasse und ging verloren...")
