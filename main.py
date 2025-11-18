# DATEI: main.py
# GEÄNDERTE DATEI: main.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import math
import time
import random

# --- NEUE IMPORTE ---
import constants as const
from tribe_manager import TribeManager
from stats_manager import StatsManager
# --- ENDE NEUE IMPORTE ---

from ui_manager import UIManager
from map_manager import MapManager
from worker_group import WorkerGroup
from tile import Tile
from research_manager import ResearchManager
from action_handler import ActionHandler
from map_interaction_handler import MapInteractionHandler
from research_handler import ResearchHandler
from building_manager import BuildingManager
from building_handler import BuildingHandler
from time_manager import TimeManager
from weather_manager import WeatherManager


# --- Haupt-Klasse ---

class StoneAgeIdle:
    
    # UI Theme
    theme = const.THEME

    def __init__(self, root):
        self.root = root
        self.root.title("Stone Age Simulation")
        self.root.geometry("1000x750")

        # --- Spielzustand (Ressourcen) ---
        self.nahrung = 50.0
        self.aeste = 20.0
        self.staemme = 0.0
        self.stein = 0.0

        # --- Spielzustand (Bevölkerung & Rollen) ---
        self.stammesmitglieder_frei = 10
        self.kinder_total = 0
        self.kinder_wachstum = [] 

        # Rollen-Pools (inaktiv)
        self.unassigned_nahrungssammler = 0
        self.unassigned_holzsammler = 0
        self.unassigned_steinsammler = 0
        self.forscher = 0
        self.unassigned_forscher = 0
        
        self.jaeger = 0
        self.jaeger_unlocked = False 
        
        # --- Spielzustand (Gruppen-Parameter) ---
        self.hygiene_percent = 100.0
        self.toxin_belastung_percent = 0.0
        self.sozialer_zusammenhalt_percent = 100.0
        self.parasiten_befall_percent = 0.0 
        self.ernaehrung_percent = 100.0 
        self.verletzungsrisiko_percent = 0.0
        
        # Gesundheits-Status (Zähler)
        self.kranke_mitglieder = 0
        self.verletzte_mitglieder = 0
        
        # Listen für Heilungs-Timer
        self.kranke_liste = [] 
        self.verletzte_liste = []
        
        # --- Spielzustand (Balancing-Werte) ---
        self.nahrungssammler_capacity = 20
        self.holzsammler_capacity = 10 
        self.steinsammler_capacity = 10
        
        # Aktive Einheiten
        self.worker_groups = []

        # --- Manager & Handler Initialisierung ---
        
        # 1. Kern-Manager
        self.map_manager = MapManager(const.MAP_WIDTH, const.MAP_HEIGHT)
        self.research_manager = ResearchManager()
        self.building_manager = BuildingManager()
        self.time_manager = TimeManager(const.SECONDS_PER_GAME_DAY, const.DAYS_PER_SEASON)
        # Wetter-Manager initialisieren
        self.weather_manager = WeatherManager(self.time_manager)

        # 2. Handler
        self.handlers = {}
        self.handlers['action'] = ActionHandler(self, None)
        self.handlers['map'] = MapInteractionHandler(self, None)
        self.handlers['research'] = ResearchHandler(self, None)
        self.handlers['building'] = BuildingHandler(self, None)

        # 3. UI Manager
        self.ui_manager = UIManager(self, self.handlers)
        
        # 4. Spezialisierte Logik-Manager
        self.tribe_manager = TribeManager(self, self.ui_manager)
        self.stats_manager = StatsManager(self, self.ui_manager, self.time_manager)
        
        # 5. Abhängigkeiten auflösen
        for key, handler in self.handlers.items():
            if key == 'ui': continue
            handler.set_ui_manager(self.ui_manager)

        # --- Spielzustand (Fortsetzung) ---
        self.lager_tile_data = self.map_manager.get_tile_data(
            self.map_manager.lager_pos[0], self.map_manager.lager_pos[1]
        )
        self.current_research_project = None

        self.selection_mode = None
        self.selection_amount = 0
        self.context_menu = self.ui_manager.create_context_menu(self.root)
        
        self.game_over = False
        self.current_speed_level = 'normal'
        self.paused_speed_level = 'normal'

        # --- Start ---
        self.ui_manager.create_widgets()
        self.game_loop()
        self.ui_update_loop()
        self.ui_manager.add_to_log("Die Simulation ist gestartet.")

    # --------------------------------------------------------------------------
    # --- 1. Haupt-Loop (Logik) ---
    # --------------------------------------------------------------------------

    def game_loop(self):
        if self.game_over: return

        if self.current_speed_level == 'pause':
            self.root.after(100, self.game_loop)
            return

        current_tick_interval_ms = const.SPEED_LEVELS[self.current_speed_level][0]
        speed_multiplier = const.SPEED_LEVELS[self.current_speed_level][1]
        
        game_time_tick_s = (current_tick_interval_ms / 1000.0) * speed_multiplier

        # Updates
        self.time_manager.update(game_time_tick_s)
        self.weather_manager.update(game_time_tick_s) # Wetter-Update

        for row in self.map_manager.grid:
            for tile in row:
                tile.update(game_time_tick_s, self.weather_manager, self.time_manager)
        
        for group in self.worker_groups:
            group.update(game_time_tick_s, self.time_manager)
            
        if self.current_research_project:
            self.handlers['research'].update_active_research(game_time_tick_s)

        self.tribe_manager.update_gruppen_parameter(game_time_tick_s)
        self.tribe_manager.update_recovery(game_time_tick_s)
        self.tribe_manager.update_hunger_status(game_time_tick_s)
        self.tribe_manager.update_geburten(game_time_tick_s)
        self.tribe_manager.update_kinder(game_time_tick_s)
        self.tribe_manager.update_passives_sammeln(game_time_tick_s)

        self.root.after(current_tick_interval_ms, self.game_loop)

    # --------------------------------------------------------------------------
    # --- 2. Haupt-Loop (UI) ---
    # --------------------------------------------------------------------------

    def ui_update_loop(self):
        if self.game_over: return
            
        current_time = time.time()
        
        # Datenaggregation
        self.stats_manager.update_gefilterten_raten(current_time)
        
        if current_time - self.stats_manager.last_plot_log_time >= const.PLOT_LOG_INTERVAL_SEC:
            self.stats_manager.log_plot_data()
            # Alle Plots aktualisieren, wenn sichtbar (Logik in Managern)
            self.stats_manager.trigger_plot_update()       # Bilanz
            self.stats_manager.trigger_tribe_plot_update() # Stamm
            self.stats_manager.trigger_weather_plot_update() # --- NEU: Wetter ---

        # UI-Update
        self.ui_manager.update_labels()

        if self.ui_manager.map_window_instance:
            assignments = self.get_tile_assignments()
            self.ui_manager.map_window_instance.draw_highlights_and_text(assignments)
            self.ui_manager.map_window_instance.draw_units(self.worker_groups)
            self.ui_manager.map_window_instance.refresh_tooltip_data()

        self.root.after(const.UI_UPDATE_INTERVAL_MS, self.ui_update_loop)

    # --------------------------------------------------------------------------
    # --- Event-Callbacks ---
    # --------------------------------------------------------------------------

    def on_resource_delivered(self, resource_type, amount):
        if resource_type == 'food':
            self.nahrung += amount
        elif resource_type == 'wood':
            self.aeste += amount
        elif resource_type == 'stone':
            self.stein += amount
            
        self.handlers['research'].check_research_trigger(
            'on_resource_delivered',
            resource_type=resource_type,
            amount=amount
        )

    def _trigger_game_over(self, message):
        if self.game_over: return
        self.game_over = True
        self.ui_manager.show_game_over_window(message)

    # --------------------------------------------------------------------------
    # --- Helfer-Methoden ---
    # --------------------------------------------------------------------------

    def get_total_stammesmitglieder_erwachsen(self):
        total_sammler = (
            self.unassigned_nahrungssammler + 
            self.unassigned_holzsammler + 
            self.unassigned_steinsammler
        )
        total_forscher = self.forscher + self.unassigned_forscher
        total_aktive_sammler = sum(g.worker_count for g in self.worker_groups)
        total_gebaeude_arbeiter = self.building_manager.get_total_workers()

        return (
            self.stammesmitglieder_frei + 
            total_sammler + 
            total_forscher + 
            self.jaeger +
            total_aktive_sammler +
            total_gebaeude_arbeiter +
            self.kranke_mitglieder +
            self.verletzte_mitglieder
        )

    def get_total_stammesmitglieder_gesamt(self):
        return (self.get_total_stammesmitglieder_erwachsen() + 
                self.kinder_total)
        
    def get_total_worker_count(self, resource_type):
        count = 0
        if resource_type == 'food': count = self.unassigned_nahrungssammler
        elif resource_type == 'wood': count = self.unassigned_holzsammler
        elif resource_type == 'stone': count = self.unassigned_steinsammler
        elif resource_type == 'forscher': count = self.unassigned_forscher + self.forscher
        elif resource_type == 'jaeger': count = self.jaeger
            
        for group in self.worker_groups:
            if group.resource_type == resource_type:
                count += group.worker_count
        return count
        
    def get_role_status_breakdown(self, role_type):
        idle = 0
        active = 0
        sick_injured = 0
        
        all_affected = self.kranke_liste + self.verletzte_liste
        
        if role_type == "nahrung":
            idle = self.unassigned_nahrungssammler
            for group in self.worker_groups:
                if group.resource_type == "food": active += group.worker_count
            for person in all_affected:
                if person.get('pool_herkunft') == 'unassigned_nahrung': sick_injured += 1
        elif role_type == "holz":
            idle = self.unassigned_holzsammler
            for group in self.worker_groups:
                if group.resource_type == "wood": active += group.worker_count
            for person in all_affected:
                if person.get('pool_herkunft') == 'unassigned_holz': sick_injured += 1
        elif role_type == "stein":
            idle = self.unassigned_steinsammler
            for group in self.worker_groups:
                if group.resource_type == "stone": active += group.worker_count
            for person in all_affected:
                if person.get('pool_herkunft') == 'unassigned_stein': sick_injured += 1
        elif role_type == "forscher":
            idle = self.unassigned_forscher
            active = self.forscher
            for person in all_affected:
                if person.get('pool_herkunft') in ['unassigned_forscher', 'forscher']: sick_injured += 1
        elif role_type == "jaeger":
            idle = self.jaeger
            for person in all_affected:
                if person.get('pool_herkunft') == 'jaeger': sick_injured += 1

        total = idle + active + sick_injured
        if active == 0 and sick_injured == 0: return f"{total} ({idle} frei)"
        if active == 0: return f"{total} (Frei: {idle}, S/V: {sick_injured})"
        return f"{total} (Frei: {idle}, Aktiv: {active}, S/V: {sick_injured})"
        
    def get_tile_assignments(self):
        assignments = {} 
        for group in self.worker_groups:
            if group.target_pos_grid:
                key = group.target_pos_grid
                if key not in assignments: assignments[key] = 0
                assignments[key] += group.worker_count
        return assignments

    def kann_kaufen(self, kosten_dict):
        if kosten_dict is None: return True
        for res, menge in kosten_dict.items():
            if getattr(self, res, 0) < menge: return False
        return True

    def bezahle_kosten(self, kosten_dict):
        if kosten_dict is None: return
        for res, menge in kosten_dict.items():
            current_val = getattr(self, res, 0)
            setattr(self, res, current_val - menge)

    def formatiere_kosten(self, kosten_dict):
        if not kosten_dict: return "Keine"
        NAMES_DE = {'nahrung': 'Nahrung', 'aeste': 'Äste', 'staemme': 'Stämme', 'stein': 'Stein'}
        parts = []
        for res, menge in kosten_dict.items():
            name = NAMES_DE.get(res, res.capitalize())
            parts.append(f"{menge} {name}")
        return ", ".join(parts)


if __name__ == "__main__":
    root = tk.Tk()
    app = StoneAgeIdle(root)
    def on_closing():
        if messagebox.askokcancel("Beenden", "Möchtest du die Simulation wirklich beenden?"):
            app.game_over = True 
            root.destroy()
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()
