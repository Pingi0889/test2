# DATEI: action_handler.py
# STATUS: KORRIGIERT (Jäger-Methoden hinzugefügt)
import constants as const 

class ActionHandler:
    def __init__(self, game, ui_manager): 
        self.game = game # game ist die StoneAgeIdle-Instanz
        self.ui_manager = ui_manager 

    def set_ui_manager(self, ui_manager):
        """Injiziert den UI-Manager."""
        self.ui_manager = ui_manager

    # --- Zuweisungs-Funktionen ---
    
    def rekrutiere_nahrungssammler(self):
        """Weist ein freies Stammesmitglied der Rolle 'Nahrungssammler' zu."""
        game = self.game
        if game.stammesmitglieder_frei > 0:
            game.stammesmitglieder_frei -= 1
            game.unassigned_nahrungssammler += 1
            self.ui_manager.add_to_log(f"Ein Stammesmitglied wurde zum Nahrungssammler ernannt (Frei: {game.unassigned_nahrungssammler}).")
        else:
            self.ui_manager.add_to_log("Keine freien Stammesmitglieder verfügbar, um Nahrungssammler zu werden.")

    def rekrutiere_holzsammler(self): 
        """Weist ein freies Stammesmitglied der Rolle 'Holzsammler' zu."""
        game = self.game
        if game.stammesmitglieder_frei > 0:
            game.stammesmitglieder_frei -= 1
            game.unassigned_holzsammler += 1 
            self.ui_manager.add_to_log(f"Ein Stammesmitglied wurde zum Holzsammler ernannt (Frei: {game.unassigned_holzsammler}).") 
        else:
            self.ui_manager.add_to_log("Keine freien Stammesmitglieder verfügbar, um Holzsammler zu werden.")

    def rekrutiere_steinsammler(self): 
        """Weist ein freies Stammesmitglied der Rolle 'Steinsammler' zu."""
        game = self.game
        if game.stammesmitglieder_frei > 0:
            game.stammesmitglieder_frei -= 1
            game.unassigned_steinsammler += 1 
            self.ui_manager.add_to_log(f"Ein Stammesmitglied wurde zum Steinsammler ernannt (Frei: {game.unassigned_steinsammler}).") 
        else:
            self.ui_manager.add_to_log("Keine freien Stammesmitglieder verfügbar, um Steinsammler zu werden.")
            
    def rekrutiere_forscher(self): 
        """Weist ein freies Stammesmitglied der Rolle 'Forscher' zu."""
        game = self.game
        if game.stammesmitglieder_frei > 0:
            game.stammesmitglieder_frei -= 1
            game.unassigned_forscher += 1
            self.ui_manager.add_to_log(f"Ein Stammesmitglied wurde zum Forscher ernannt (Frei: {game.unassigned_forscher}).")
        else:
            self.ui_manager.add_to_log("Keine freien Stammesmitglieder verfügbar, um Forscher zu werden.")

    # --- NEU: Jäger Rekrutierung ---
    def rekrutiere_jaeger(self):
        """Weist ein freies Stammesmitglied der Rolle 'Jäger' zu."""
        game = self.game
        if game.stammesmitglieder_frei > 0:
            game.stammesmitglieder_frei -= 1
            game.jaeger += 1
            self.ui_manager.add_to_log(f"Ein Stammesmitglied wurde zum Jäger ernannt (Jäger: {game.jaeger}).")
        else:
            self.ui_manager.add_to_log("Keine freien Stammesmitglieder verfügbar, um Jäger zu werden.")

    # --- Entlassen-Funktionen ---
    
    def entlasse_nahrungssammler(self):
        """Entlässt einen *untätigen* Nahrungssammler zurück in den Pool."""
        game = self.game
        if game.unassigned_nahrungssammler > 0:
            game.unassigned_nahrungssammler -= 1
            game.stammesmitglieder_frei += 1
            self.ui_manager.add_to_log(f"Ein freier Nahrungssammler wurde entlassen (Freie Sammler: {game.unassigned_nahrungssammler}).")
        else:
            self.ui_manager.add_to_log("Keine freien Nahrungssammler zum Entlassen vorhanden.")

    def entlasse_holzsammler(self):
        """Entlässt einen *untätigen* Holzsammler zurück in den Pool der freien Stammesmitglieder."""
        game = self.game
        if game.unassigned_holzsammler > 0:
            game.unassigned_holzsammler -= 1
            game.stammesmitglieder_frei += 1
            self.ui_manager.add_to_log(f"Ein freier Holzsammler wurde entlassen (Freie Sammler: {game.unassigned_holzsammler}).")
        else:
            self.ui_manager.add_to_log("Keine freien Holzsammler zum Entlassen vorhanden. (Aktive Sammler können nicht entlassen werden).")

    def entlasse_steinsammler(self):
        """Entlässt einen *untätigen* Steinsammler zurück in den Pool der freien Stammesmitglieder."""
        game = self.game
        if game.unassigned_steinsammler > 0:
            game.unassigned_steinsammler -= 1
            game.stammesmitglieder_frei += 1
            self.ui_manager.add_to_log(f"Ein freier Steinsammler wurde entlassen (Freie Sammler: {game.unassigned_steinsammler}).")
        else:
            self.ui_manager.add_to_log("Keine freien Steinsammler zum Entlassen vorhanden. (Aktive Sammler können nicht entlassen werden).")
            
    def entlasse_forscher(self):
        """Entlässt einen *untätigen* Forscher zurück in den Pool der freien Stammesmitglieder."""
        game = self.game
        if game.unassigned_forscher > 0:
            game.unassigned_forscher -= 1
            game.stammesmitglieder_frei += 1
            self.ui_manager.add_to_log(f"Ein freier Forscher wurde entlassen (Freie Forscher: {game.unassigned_forscher}).")
        else:
            self.ui_manager.add_to_log("Keine freien Forscher zum Entlassen vorhanden. (Forscher in Projekten können nicht entlassen werden).")

    # --- NEU: Jäger Entlassen ---
    def entlasse_jaeger(self):
        """Entlässt einen Jäger zurück in den Pool der freien Stammesmitglieder."""
        game = self.game
        if game.jaeger > 0:
            game.jaeger -= 1
            game.stammesmitglieder_frei += 1
            self.ui_manager.add_to_log(f"Ein Jäger wurde entlassen (Frei: {game.stammesmitglieder_frei}).")
        else:
            self.ui_manager.add_to_log("Keine Jäger zum Entlassen vorhanden.")

    # --- Spielgeschwindigkeits-Funktionen ---
    
    def set_speed(self, level):
        """Setzt die Spielgeschwindigkeit auf ein bestimmtes Level."""
        if self.game.game_over: return
        
        if level == self.game.current_speed_level:
            return
        
        if level in const.SPEED_LEVELS and level != 'pause':
            was_paused = self.game.current_speed_level == 'pause'
            
            self.game.current_speed_level = level
            self.game.paused_speed_level = level 
            self.ui_manager.add_to_log(f"Geschwindigkeit auf '{level}' gesetzt.")
            
            if was_paused:
                self.game.game_loop()

            if self.ui_manager and self.ui_manager.overview_tab:
                try:
                    new_index = const.SPEED_LEVEL_KEYS.index(level)
                    self.ui_manager.overview_tab.speed_slider_var.set(float(new_index))
                except (ValueError, AttributeError):
                    pass

    
    def set_speed_from_slider(self, value_str):
        """
        Setzt die Spielgeschwindigkeit basierend auf dem Slider-Wert (0-4).
        Wird aufgerufen, wenn die Maustaste losgelassen wird.
        """
        if self.game.game_over: return
        
        try:
            value = int(round(float(value_str)))
            
            if 0 <= value < len(const.SPEED_LEVEL_KEYS):
                level_name = const.SPEED_LEVEL_KEYS[value]
                self.set_speed(level_name)
        except (ValueError, IndexError):
            print(f"Ungültiger Slider-Wert empfangen: {value_str}")
            self.set_speed('normal') 
        
    def toggle_pause(self):
        """Schaltet die Pause ein oder aus."""
        if self.game.game_over: return
        
        if self.game.current_speed_level == 'pause':
            self.set_speed(self.game.paused_speed_level)
            self.ui_manager.add_to_log("Spiel fortgesetzt.")
        else:
            self.game.paused_speed_level = self.game.current_speed_level
            self.game.current_speed_level = 'pause'
            self.ui_manager.add_to_log("Spiel pausiert.")
