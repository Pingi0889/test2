# DATEI: stats_manager.py
# GEÄNDERTE DATEI: stats_manager.py
import time

# Importiere die Konstanten
import constants as const

class StatsManager:
    """
    Verwaltet die Aggregation von Statistiken, Raten-Glättung und die
    Vorbereitung von Plot-Daten für alle Tabs (Bilanz, Stamm, Wetter).
    """
    def __init__(self, game_instance, ui_manager, time_manager):
        self.game = game_instance
        self.ui_manager = ui_manager
        self.time_manager = time_manager

        # Statistik & Plotting (Bilanz)
        self.nahrung_verbrauch_stats = {
            'frei': 0,
            'kinder': 0,
            'forscher': 0, 
            'forscher_aktiv': 0,
            'forscher_untatig': 0,
            'jaeger': 0,
            'sammler_inaktiv': 0,
            'sammler_aktiv': 0,
            'gebaeude': 0,
            'verderb': 0,
            'total_verbrauch_stamm': 0,
            'kranke': 0,
            'verletzte': 0,
            'produktion_passiv': 0
        }
        
        # Detaillierte Gruppen-Statistiken für den Stamm-Tab
        self.group_stats = {
            # Hygiene
            'hygiene_abnahme_rate_sec': 0.0,
            'hygiene_regen_mod': 1.0,
            # Zusammenhalt
            'zusammenhalt_aenderung_rate_sec': 0.0,
            # Parasiten
            'parasiten_aenderung_rate_sec': 0.0,
            # Verletzungsrisiko (Erweitert für Anzeige)
            'verletzung_risk_avg_percent': 0.0,  # Durchschnittswert
            'verletzung_risk_max_percent': 0.0,  # Höchster Einzelwert
            'verletzung_risk_status_mod': 1.0,   # Modifikator durch Status
            'verletzung_risk_mod_reasons': [],   # Liste von Strings
            'verletzung_risk_breakdown': [],     # Liste für Details
            # Krankheit
            'krankheit_chance_pro_sec': 0.0,
        }
        
        # Plotting History (Bilanz-Tab)
        self.resource_history = {res: [] for res in ['nahrung', 'aeste', 'staemme', 'stein']}
        self.gefilterte_raten_sec = {res: 0.0 for res in ['nahrung', 'aeste', 'staemme', 'stein']}
        self.long_term_resource_history = {res: [] for res in ['nahrung', 'aeste', 'staemme', 'stein']}
        self.last_plot_log_time = time.time()

        # Plotting History (Stamm-Tab)
        self.group_stats_history = {
            key: [] for key in const.TRIBE_PLOT_STATUS_KEYS.values()
        }
        
        # Plotting History (Wetter-Tab)
        # Initialisiert basierend auf den erweiterten Keys in constants.py
        self.weather_history = {
            key: [] for key in const.WEATHER_PLOT_STATUS_KEYS.values()
        }


    # --------------------------------------------------------------------------
    # --- Haupt-Update-Methoden (aufgerufen von main.ui_update_loop) ---
    # --------------------------------------------------------------------------

    def update_gefilterten_raten(self, current_time):
        """
        Berechnet den gleitenden Durchschnitt der Ressourcenänderung (für Anzeige im UI).
        """
        ressourcen = ['nahrung', 'aeste', 'staemme', 'stein']
        
        for res_name in ressourcen:
            history = self.resource_history[res_name]
            current_value = getattr(self.game, res_name)
            history.append((current_time, current_value))
            
            cutoff_time = current_time - const.SMOOTHING_INTERVAL_SEC
            while history and history[0][0] < cutoff_time:
                history.pop(0)

            if len(history) > 1:
                time_delta = history[-1][0] - history[0][0]
                value_delta = history[-1][1] - history[0][1]
                
                if time_delta > 0:
                    self.gefilterte_raten_sec[res_name] = value_delta / time_delta
                else:
                    self.gefilterte_raten_sec[res_name] = 0.0
            else:
                self.gefilterte_raten_sec[res_name] = 0.0

    def log_plot_data(self):
        """
        Speichert Datenpunkte für alle Plots (Bilanz, Stamm, Wetter).
        """
        current_time = self.time_manager.game_time_seconds_total
        
        # 1. Ressourcen-Verlauf (Bilanz-Tab)
        ressourcen = ['nahrung', 'aeste', 'staemme', 'stein']
        for res_name in ressourcen:
            history = self.long_term_resource_history[res_name]
            current_value = max(0.0, getattr(self.game, res_name))
            history.append((current_time, current_value))
            
            cutoff_time = current_time - const.PLOT_MAX_HISTORY_SEC
            while history and history[0][0] < cutoff_time:
                history.pop(0)
                
        # 2. Gruppen-Status-Verlauf (Stamm-Tab)
        group_stats_to_log = {
            'hygiene': self.game.hygiene_percent,
            'zusammenhalt': self.game.sozialer_zusammenhalt_percent,
            'parasiten': self.game.parasiten_befall_percent,
            'ernaehrung': self.game.ernaehrung_percent,
            'verletzung': self.game.verletzungsrisiko_percent 
        }
        
        for key, value in group_stats_to_log.items():
            if key in self.group_stats_history:
                history = self.group_stats_history[key]
                history.append((current_time, value))
                
                cutoff_time = current_time - const.TRIBE_PLOT_MAX_HISTORY_SEC
                while history and history[0][0] < cutoff_time:
                    history.pop(0)

        # 3. Wetter-Verlauf (Wetter-Tab)
        wm = self.game.weather_manager
        
        # Wir loggen jetzt auch Luftdruck, Bewölkung und gefühlte Temperatur
        weather_stats_to_log = {
            'temp': wm.current_temperature_celsius,
            'app_temp': wm.current_apparent_temp_celsius,
            'pressure': wm.current_pressure_hpa,
            'clouds': wm.current_cloud_coverage_percent * 100.0, # Umwandlung in % für Plot
            'humidity': wm.current_humidity_percent,
            'wind': wm.current_wind_speed_kmh,
            'solar': wm.current_solar_radiation_w_m2,
            'precip': wm.current_precipitation_mm_hr
        }

        for key, value in weather_stats_to_log.items():
            # Nur loggen, wenn der Key auch in der History existiert (Sicherheit)
            if key in self.weather_history:
                history = self.weather_history[key]
                history.append((current_time, value))
                
                # Begrenzung der Historie (Speicheroptimierung)
                cutoff_time = current_time - const.WEATHER_PLOT_MAX_HISTORY_SEC
                while history and history[0][0] < cutoff_time:
                    history.pop(0)
        
        self.last_plot_log_time = time.time()


    def trigger_plot_update(self):
        """Aktualisiert den Plot im Bilanz-Tab."""
        if not self.ui_manager or not self.ui_manager.balance_tab:
            return
            
        try:
            resource_name = self.ui_manager.balance_tab.active_balance_tab
            timespan_sec = self.ui_manager.balance_tab.active_plot_timespan_sec
            
            if resource_name not in self.long_term_resource_history:
                return
                
            history_data = self.long_term_resource_history[resource_name]
            current_game_time_sec = self.time_manager.game_time_seconds_total
            
            plot_times_min = []
            plot_values = []
            
            cutoff_time_sec = current_game_time_sec - timespan_sec

            for timestamp, value in history_data:
                if timestamp >= cutoff_time_sec:
                    absolute_time_min = timestamp / 60.0
                    plot_times_min.append(absolute_time_min)
                    plot_values.append(value)
            
            # Ruft den UIManager für den *Bilanz*-Tab
            self.ui_manager.trigger_plot_update(
                plot_times_min,
                plot_values,
                resource_name,
                timespan_sec,
                current_game_time_sec
            )
        except Exception as e:
            print(f"Fehler in trigger_plot_update (Bilanz): {e}")

    def trigger_tribe_plot_update(self):
        """Aktualisiert den Plot im Stamm-Tab."""
        if not self.ui_manager or not self.ui_manager.tribe_tab:
            return
            
        try:
            # Holt die UI-Einstellungen aus dem Stamm-Tab
            status_key = self.ui_manager.tribe_tab.active_status_key
            timespan_sec = self.ui_manager.tribe_tab.active_plot_timespan_sec
            
            if status_key not in self.group_stats_history:
                return
                
            history_data = self.group_stats_history[status_key]
            current_game_time_sec = self.time_manager.game_time_seconds_total
            
            plot_times_min = []
            plot_values = []
            
            cutoff_time_sec = current_game_time_sec - timespan_sec

            for timestamp, value in history_data:
                if timestamp >= cutoff_time_sec:
                    absolute_time_min = timestamp / 60.0
                    plot_times_min.append(absolute_time_min)
                    plot_values.append(value)
            
            # Ruft den UIManager für den *Stamm*-Tab
            self.ui_manager.trigger_tribe_plot_update(
                plot_times_min,
                plot_values,
                status_key, 
                timespan_sec,
                current_game_time_sec
            )
        except Exception as e:
            if isinstance(e, AttributeError):
                pass 
            else:
                print(f"Fehler in trigger_tribe_plot_update (Stamm): {e}")

    def trigger_weather_plot_update(self):
        """Aktualisiert den Plot im Wetter-Tab."""
        if not self.ui_manager or not self.ui_manager.weather_tab:
            return
            
        try:
            # Holt die UI-Einstellungen aus dem Wetter-Tab
            status_key = self.ui_manager.weather_tab.active_status_key
            timespan_sec = self.ui_manager.weather_tab.active_plot_timespan_sec
            
            if status_key not in self.weather_history:
                return
                
            history_data = self.weather_history[status_key]
            current_game_time_sec = self.time_manager.game_time_seconds_total
            
            plot_times_min = []
            plot_values = []
            
            cutoff_time_sec = current_game_time_sec - timespan_sec

            for timestamp, value in history_data:
                if timestamp >= cutoff_time_sec:
                    absolute_time_min = timestamp / 60.0
                    plot_times_min.append(absolute_time_min)
                    plot_values.append(value)
            
            # Ruft den UIManager für den *Wetter*-Tab
            self.ui_manager.trigger_weather_plot_update(
                plot_times_min,
                plot_values,
                status_key, 
                timespan_sec,
                current_game_time_sec
            )
        except Exception as e:
            if isinstance(e, AttributeError):
                pass 
            else:
                print(f"Fehler in trigger_weather_plot_update: {e}")
