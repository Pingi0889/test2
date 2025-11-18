# DATEI: ui_weather_tab.py
# GEÄNDERTE DATEI: ui_weather_tab.py
import tkinter as tk
from tkinter import ttk
import constants as const
from functools import partial 

class WeatherTab:
    """
    Verwaltet alle Widgets und Updates für den "Wetter"-Tab.
    Zeigt Verläufe von Temperatur, Wind, Luftdruck etc. an.
    """

    def __init__(self, game, theme, plot_manager):
        self.game = game
        self.theme = theme
        self.plot_manager = plot_manager 

        # --- UI-Status ---
        # Standardmäßig Temperatur anzeigen
        self.active_status_key = 'temp' 
        # Standard-Zeitfenster (5 Min)
        self.active_plot_timespan_sec = const.TRIBE_PLOT_TIMESPANS['5 Min'] 

        # Mapping für Dropdown und Buttons
        self.status_keys_map = const.WEATHER_PLOT_STATUS_KEYS
        self.plot_timespan_map = const.TRIBE_PLOT_TIMESPANS

        # --- Widget-Referenzen ---
        self.status_combobox = None
        self.plot_buttons = {} 
        self.info_label = None

    def create_widgets(self, parent_frame):
        """Erstellt den Inhalt des Wetter-Tabs."""
        
        # Haupt-Container (Split-View)
        main_paned_window = ttk.PanedWindow(parent_frame, orient=tk.HORIZONTAL)
        main_paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- 1. Linke Seite (Steuerung & Info) ---
        left_frame = ttk.Frame(main_paned_window, style="TFrame")
        main_paned_window.add(left_frame, weight=1) 

        # 1a. Dropdown-Auswahl für den Graphen
        dropdown_frame = ttk.Frame(left_frame, style="TFrame")
        dropdown_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(dropdown_frame, text="Parameter:", style="Primary.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        
        dropdown_values = list(self.status_keys_map.keys())
        self.status_combobox = ttk.Combobox(
            dropdown_frame, 
            values=dropdown_values, 
            state="readonly",
            style="Tribe.TCombobox",
            font=self.theme['FONT_BOLD']
        )
        self.status_combobox.set(dropdown_values[0]) # Setzt 'Temperatur' als Standard
        self.status_combobox.pack(fill=tk.X, expand=True, side=tk.RIGHT)
        self.status_combobox.bind("<<ComboboxSelected>>", self._on_status_selected)
        
        # 1b. Info-Box (Aktuelle Werte im Detail)
        info_frame = ttk.LabelFrame(left_frame, text="Aktuelle Werte", style="Primary.TLabelframe", padding=10)
        info_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.info_label = ttk.Label(
            info_frame, 
            text="Lade Daten...", 
            style="Secondary.TLabel", 
            justify=tk.LEFT,
            font=self.theme['FONT_NORMAL']
        )
        self.info_label.pack(anchor="nw")

        # --- 2. Rechte Seite (Plot) ---
        right_frame = ttk.Frame(main_paned_window, style="TFrame")
        main_paned_window.add(right_frame, weight=3) 

        # 2a. Plot-Kontroll-Buttons (Zeitfenster)
        plot_controls_frame = ttk.Frame(right_frame, style="TFrame")
        plot_controls_frame.pack(fill=tk.X, pady=(0, 5))

        for (text, timespan_sec) in self.plot_timespan_map.items():
            callback = partial(self._set_plot_timespan, timespan_sec)
            
            btn = ttk.Button(
                plot_controls_frame, 
                text=text, 
                style="Bilanz.TButton", 
                command=callback
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
            self.plot_buttons[timespan_sec] = btn

        # 2b. Plot-Canvas (Hier wird der Graph gezeichnet)
        plot_canvas_frame = ttk.Frame(right_frame, style="TFrame", relief=tk.SUNKEN, borderwidth=1)
        plot_canvas_frame.pack(fill=tk.BOTH, expand=True)

        if self.plot_manager:
            self.plot_manager.embed_plot(plot_canvas_frame)
        else:
            ttk.Label(plot_canvas_frame, text="Plot-Feature nicht verfügbar.", style="Warn.TLabel").pack(padx=10, pady=10)

        # --- Initialisierung ---
        # Trigger einmalig, um den initialen Status zu setzen
        self._on_status_selected(None)
        self._set_plot_timespan(self.active_plot_timespan_sec, _initial_call=True)


    def update(self):
        """
        Aktualisiert die Text-Labels auf der linken Seite mit Echtzeitdaten.
        """
        wm = self.game.weather_manager
        
        # Status-Text
        state_display = wm.current_weather_state_display
        if wm.current_precipitation_mm_hr > 0:
            state_display += f" ({wm.current_precipitation_mm_hr:.1f} mm/h)"
        
        # Trend-Pfeil für Druck
        pressure_arrow = ""
        if wm.current_pressure_hpa < wm.pressure_trend_target - 1: pressure_arrow = "↗" # Steigt
        elif wm.current_pressure_hpa > wm.pressure_trend_target + 1: pressure_arrow = "↘" # Fällt
        
        # Baut den Info-Text zusammen
        info_text = (
            f"Zustand: {state_display}\n\n"
            f"Temperatur: {wm.current_temperature_celsius:.1f} °C\n"
            f"Gefühlt: {wm.current_apparent_temp_celsius:.1f} °C\n\n"
            f"Luftdruck: {wm.current_pressure_hpa:.0f} hPa {pressure_arrow}\n"
            f"Bewölkung: {int(wm.current_cloud_coverage_percent * 100)} %\n"
            f"Luftfeuchtigkeit: {wm.current_humidity_percent:.0f} %\n\n"
            f"Wind: {wm.current_wind_speed_kmh:.1f} km/h\n"
            f"Sonne: {wm.current_solar_radiation_w_m2:.0f} W/m²\n"
        )
        self.info_label.config(text=info_text)


    def trigger_weather_plot_update(self, plot_times_min, plot_values, status_key, timespan_sec, current_game_time_sec):
        """
        Wird vom UIManager (via StatsManager) aufgerufen, wenn neue Plot-Daten vorliegen.
        Leitet die Daten an den PlotManager weiter.
        """
        if self.plot_manager:
            
            # Manuelle Y-Achsen-Limits für bestimmte Wetterwerte definieren
            # 'auto' bedeutet: Dynamischer Zoom auf Datenbereich (nicht zwingend bei 0 beginnend)
            y_max = None
            
            if status_key == 'temp' or status_key == 'app_temp':
                y_max = 40.0 
            elif status_key == 'humidity' or status_key == 'clouds':
                y_max = 100.0 
            elif status_key == 'solar':
                y_max = 1200.0 
            elif status_key == 'wind':
                y_max = 100.0 
            elif status_key == 'precip':
                y_max = 20.0
            elif status_key == 'pressure':
                # WICHTIG: Aktiviert den neuen Auto-Zoom-Modus im PlotManager
                y_max = 'auto' 

            # Update des Plots aufrufen
            self.plot_manager.update_plot(
                plot_times_min, 
                plot_values, 
                status_key, 
                timespan_sec,
                current_game_time_sec,
                is_resource=False, 
                y_limit_max=y_max
            )

    # --- Event-Handler ---

    def _on_status_selected(self, event):
        """Wird aufgerufen, wenn der Nutzer einen Parameter im Dropdown wählt."""
        selected_text = self.status_combobox.get()
        new_key = self.status_keys_map.get(selected_text)
        
        if not new_key:
            return
            
        # Nur aktualisieren, wenn sich wirklich was ändert oder initial aufgerufen
        if event is None or new_key != self.active_status_key:
            self.active_status_key = new_key
            
            # Fordert sofortiges Update beim StatsManager an
            if hasattr(self.game, 'stats_manager'):
                self.game.stats_manager.trigger_weather_plot_update()


    def _set_plot_timespan(self, timespan_sec, _initial_call=False):
        """Wird aufgerufen, wenn der Nutzer ein Zeitfenster (z.B. 5 Min) wählt."""
        self.active_plot_timespan_sec = timespan_sec
        
        # Button-Styles aktualisieren
        for ts, btn in self.plot_buttons.items():
            if ts == timespan_sec:
                btn.config(style="Active.Bilanz.TButton")
            else:
                btn.config(style="Bilanz.TButton")

        # Sofortiges Update anfordern
        if not _initial_call and hasattr(self.game, 'stats_manager'):
            self.game.stats_manager.trigger_weather_plot_update()
