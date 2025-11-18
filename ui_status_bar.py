# DATEI: ui_status_bar.py
# GEÄNDERTE DATEI: ui_status_bar.py
import tkinter as tk
from tkinter import ttk

class StatusBar:
    """
    Verwaltet alle Widgets und Updates für die Statusleiste (oben).
    Zeigt jetzt auch den Luftdruck an.
    """

    def __init__(self, parent_frame, game_instance, theme):
        self.parent_frame = parent_frame 
        self.game = game_instance
        self.theme = theme
        
        # Wetter-Daten
        self.weather_state_label = None
        self.temperature_label = None
        self.humidity_label = None
        self.wind_label = None
        self.solar_label = None
        self.pressure_label = None # NEU
        
        # Gruppen-Parameter
        self.sozialer_zusammenhalt_label = None
        self.hygiene_label = None
        self.ernaehrung_label = None 
        self.toxin_label = None 
        self.parasiten_label = None 
        self.verletzungsrisiko_label = None 

    def create_widgets(self):
        """Erstellt die Widgets in der Statusleiste."""
        
        style = ttk.Style()
        
        style.configure("Status.TFrame", 
                        background=self.theme['BG_SECONDARY'])
        
        style.configure("Status.TLabel", 
                        font=self.theme['FONT_NORMAL'],
                        background=self.theme['BG_SECONDARY'],
                        foreground=self.theme['text_light'])
        
        style.configure("StatusBold.TLabel", 
                        font=self.theme['FONT_BOLD'],
                        background=self.theme['BG_SECONDARY'],
                        foreground=self.theme['text_light'])
                        
        # Farb-Styles
        style.configure("Status.Good.TLabel", 
                        font=self.theme['FONT_NORMAL'],
                        background=self.theme['BG_SECONDARY'],
                        foreground='#4CAF50') # Grün
        style.configure("Status.Warn.TLabel", 
                        font=self.theme['FONT_NORMAL'],
                        background=self.theme['BG_SECONDARY'],
                        foreground='#FFC107') # Orange
        style.configure("Status.Bad.TLabel", 
                        font=self.theme['FONT_BOLD'], 
                        background=self.theme['BG_SECONDARY'],
                        foreground='#FF5722') # Rot

        # --- Linke Seite (Wetter) ---
        weather_frame = ttk.Frame(self.parent_frame, style="Status.TFrame")
        weather_frame.pack(side=tk.LEFT, padx=10, pady=5)

        # Icon
        weather_icon_label = ttk.Label(weather_frame, text="☀️", 
                                       style="Status.TLabel", 
                                       font=(self.theme['FONT_FAMILY'], 14))
        weather_icon_label.pack(side=tk.LEFT, padx=(0, 5))

        # Haupt-Wetter
        self.weather_state_label = ttk.Label(weather_frame, text="Wetter...", 
                                             style="StatusBold.TLabel")
        self.weather_state_label.pack(side=tk.LEFT, anchor='w')

        # Temperatur
        self.temperature_label = ttk.Label(weather_frame, text="--°C", 
                                           style="Status.TLabel", 
                                           width=6, anchor='w')
        self.temperature_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Trennlinie
        sep = ttk.Separator(self.parent_frame, orient=tk.VERTICAL)
        sep.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=5)

        # --- Detail-Wetter ---
        details_frame = ttk.Frame(self.parent_frame, style="Status.TFrame")
        details_frame.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Luftdruck (NEU)
        self.pressure_label = ttk.Label(details_frame, text="⏲ -- hPa", 
                                        style="Status.TLabel", width=12)
        self.pressure_label.pack(side=tk.LEFT, padx=5)
        
        # Feuchte
        self.humidity_label = ttk.Label(details_frame, text="💧 --%", 
                                        style="Status.TLabel", width=7)
        self.humidity_label.pack(side=tk.LEFT, padx=5)
        
        # Wind
        self.wind_label = ttk.Label(details_frame, text="💨 -- km/h", 
                                    style="Status.TLabel", width=10)
        self.wind_label.pack(side=tk.LEFT, padx=5)
        
        # Solar
        self.solar_label = ttk.Label(details_frame, text="💡 -- W/m²", 
                                     style="Status.TLabel", width=10)
        self.solar_label.pack(side=tk.LEFT, padx=5)
        
        # --- Rechte Seite (Stamm-Status) ---
        status_frame = ttk.Frame(self.parent_frame, style="Status.TFrame")
        status_frame.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Wichtige Status (von rechts nach links)
        
        self.verletzungsrisiko_label = ttk.Label(status_frame, text="Risiko: 0%",
                                                style="Status.Good.TLabel")
        self.verletzungsrisiko_label.pack(side=tk.RIGHT, padx=10)
        
        self.parasiten_label = ttk.Label(status_frame, text="Parasiten: 0%",
                                         style="Status.Good.TLabel")
        self.parasiten_label.pack(side=tk.RIGHT, padx=10)
        
        self.toxin_label = ttk.Label(status_frame, text="Toxin: 0%",
                                      style="Status.Good.TLabel")
        self.toxin_label.pack(side=tk.RIGHT, padx=10)

        self.ernaehrung_label = ttk.Label(status_frame, text="Ernährung: --%",
                                          style="Status.Good.TLabel")
        self.ernaehrung_label.pack(side=tk.RIGHT, padx=10)
        
        self.sozialer_zusammenhalt_label = ttk.Label(status_frame, text="Zusammenhalt: --%",
                                                     style="Status.Good.TLabel")
        self.sozialer_zusammenhalt_label.pack(side=tk.RIGHT, padx=10)
                                                    
        self.hygiene_label = ttk.Label(status_frame, text="Hygiene: --%",
                                       style="Status.Good.TLabel")
        self.hygiene_label.pack(side=tk.RIGHT, padx=10)
        
        # Trennlinie
        sep_right = ttk.Separator(self.parent_frame, orient=tk.VERTICAL)
        sep_right.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=5)


    def update(self):
        """Aktualisiert alle Anzeigen in der Leiste."""
        
        # === Wetter ===
        try:
            display_strings = self.game.weather_manager.get_display_strings()
            
            if self.weather_state_label:
                self.weather_state_label.config(text=display_strings['state'])
            if self.temperature_label:
                # Zeige jetzt auch "Gefühlt" im Tooltip oder einfach nur die Temp oben
                self.temperature_label.config(text=display_strings['temperature'])
            if self.pressure_label:
                self.pressure_label.config(text=f"⏲ {display_strings['pressure']}")
            if self.humidity_label:
                self.humidity_label.config(text=f"💧 {display_strings['humidity']}")
            if self.wind_label:
                self.wind_label.config(text=f"💨 {display_strings['wind']}")
            if self.solar_label:
                self.solar_label.config(text=f"💡 {display_strings['solar']}")
                
        except AttributeError:
            pass
                
        # === Gruppen-Parameter ===
        try:
            # 1. Hygiene
            hygiene = self.game.hygiene_percent
            self.hygiene_label.config(text=f"Hygiene: {int(hygiene)}%")
            if hygiene < 25:
                self.hygiene_label.config(style="Status.Bad.TLabel")
            elif hygiene < 50:
                self.hygiene_label.config(style="Status.Warn.TLabel")
            else:
                self.hygiene_label.config(style="Status.Good.TLabel")

            # 2. Sozialer Zusammenhalt
            zusammenhalt = self.game.sozialer_zusammenhalt_percent
            self.sozialer_zusammenhalt_label.config(text=f"Zusammenhalt: {int(zusammenhalt)}%")
            if zusammenhalt < 30:
                self.sozialer_zusammenhalt_label.config(style="Status.Bad.TLabel")
            elif zusammenhalt < 60:
                self.sozialer_zusammenhalt_label.config(style="Status.Warn.TLabel")
            else:
                self.sozialer_zusammenhalt_label.config(style="Status.Good.TLabel")
                
            # 3. Ernährung
            ernaehrung = self.game.ernaehrung_percent
            self.ernaehrung_label.config(text=f"Ernährung: {int(ernaehrung)}%")
            if ernaehrung < 25:
                self.ernaehrung_label.config(style="Status.Bad.TLabel")
            elif ernaehrung < 50:
                self.ernaehrung_label.config(style="Status.Warn.TLabel")
            else:
                self.ernaehrung_label.config(style="Status.Good.TLabel")
                
            # 4. Toxinbelastung
            toxin = self.game.toxin_belastung_percent
            self.toxin_label.config(text=f"Toxin: {int(toxin)}%")
            if toxin > 50:
                self.toxin_label.config(style="Status.Bad.TLabel")
            elif toxin > 20:
                self.toxin_label.config(style="Status.Warn.TLabel")
            else:
                self.toxin_label.config(style="Status.Good.TLabel")
            
            # 5. Parasiten
            parasiten = self.game.parasiten_befall_percent
            self.parasiten_label.config(text=f"Parasiten: {int(parasiten)}%")
            if parasiten > 50:
                self.parasiten_label.config(style="Status.Bad.TLabel")
            elif parasiten > 10:
                self.parasiten_label.config(style="Status.Warn.TLabel")
            else:
                self.parasiten_label.config(style="Status.Good.TLabel")
                
            # 6. Verletzungsrisiko
            risiko = self.game.verletzungsrisiko_percent
            self.verletzungsrisiko_label.config(text=f"Risiko: {risiko:.2f}%")
            
            if risiko > 0.5: 
                self.verletzungsrisiko_label.config(style="Status.Bad.TLabel")
            elif risiko > 0.2: 
                self.verletzungsrisiko_label.config(style="Status.Warn.TLabel")
            else:
                self.verletzungsrisiko_label.config(style="Status.Good.TLabel")

        except AttributeError:
            if self.hygiene_label:
                self.hygiene_label.config(text="Init...")
