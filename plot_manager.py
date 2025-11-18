# DATEI: plot_manager.py
# GEÄNDERTE DATEI: plot_manager.py
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class PlotManager:
    """
    Kapselt die gesamte matplotlib-Logik, um ein Echtzeit-Diagramm 
    in das Tkinter-UI zu integrieren.
    """
    
    # Farbschema für die Graphen
    PLOT_COLORS = {
        # Ressourcen
        'nahrung': '#4CAF50',  # Grün
        'aeste': '#D2691E',    # Braun
        'staemme': '#8B4513',   # Dunkelbraun
        'stein': '#696969',    # Grau
        
        # Stamm-Status
        'hygiene': '#0288D1',    # Blau
        'zusammenhalt': '#FBC02D', # Gelb/Gold
        'parasiten': '#C2185B',  # Pink/Magenta
        'ernaehrung': '#FF5722', # Orange/Rot
        'verletzung': '#D32F2F', # Rot
        
        # Wetter-Parameter
        'temp': '#FF9800',      # Orange (Temperatur)
        'app_temp': '#FF5722',  # Dunkelorange (Gefühlt)
        'humidity': '#03A9F4',  # Hellblau (Feuchtigkeit)
        'wind': '#90A4AE',      # Blaugrau (Wind)
        'solar': '#FFEB3B',     # Helles Gelb (Sonne)
        'precip': '#3F51B5',    # Dunkelblau (Regen)
        'pressure': '#9C27B0',  # Lila (Druck)
        'clouds': '#78909C',    # Grau (Wolken)
        
        'default': '#f0f0e0'   # Standard-Textfarbe
    }

    def __init__(self, theme):
        """
        Initialisiert die matplotlib-Figur und die Achse mit dem 
        übergebenen UI-Theme.
        """
        self.theme = theme
        
        # Erstellt die Figur (den Container)
        self.fig = Figure(figsize=(8, 4), dpi=100, facecolor=theme['BG_SECONDARY'])
        self.fig.subplots_adjust(left=0.1, right=0.95, top=0.9, bottom=0.2) 

        # Erstellt die Achse (den eigentlichen Plot-Bereich)
        self.ax = self.fig.add_subplot(111, facecolor=theme['BG_WIDGET'])
        
        self.canvas = None 

    def embed_plot(self, parent_frame):
        """Erstellt das Tkinter-Canvas-Widget."""
        self.canvas = FigureCanvasTkAgg(self.fig, master=parent_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True, side='top', pady=(10,0))
        
        self._apply_theme_styling()
        self.canvas.draw()

    def _apply_theme_styling(self):
        """Wendet das Theme auf Achsen und Ränder an."""
        theme = self.theme
        text_color = theme['TEXT_SECONDARY']
        header_color = theme['TEXT_PRIMARY']
        
        # Achsen-Farben
        self.ax.spines['top'].set_color(text_color)
        self.ax.spines['bottom'].set_color(text_color)
        self.ax.spines['left'].set_color(text_color)
        self.ax.spines['right'].set_color(text_color)
        
        # Tick-Farben
        self.ax.tick_params(axis='x', colors=text_color)
        self.ax.tick_params(axis='y', colors=text_color)
        
        # Label-Farben
        self.ax.xaxis.label.set_color(text_color)
        self.ax.yaxis.label.set_color(header_color)
        
        # Titel-Farbe
        self.ax.title.set_color(header_color)

    def update_plot(self, absolute_times_min, values, key_name, 
                    active_timespan_sec, current_game_time_sec,
                    is_resource=True, y_limit_max=None):
        """
        Zeichnet den Graphen neu.
        
        Args:
            is_resource (bool): True = Auto-Skalierung + Label "Menge". False = Label "Wert".
            y_limit_max (float | str | None): 
                - None: Fix 0-100 (für Prozentwerte).
                - float: Startet bei 0 (oder min<0), geht bis max(Werte, y_limit_max).
                - 'auto': Zoomt komplett auf die Daten (Min bis Max), start nicht bei 0.
        """
        if self.canvas is None:
            return

        self.ax.clear()
        self._apply_theme_styling()
        
        plot_color = self.PLOT_COLORS.get(key_name, self.PLOT_COLORS['default'])
        
        if absolute_times_min and values:
            self.ax.plot(absolute_times_min, values, color=plot_color, linewidth=1.5)
            self.ax.fill_between(absolute_times_min, values, color=plot_color, alpha=0.2)
            
            # --- Y-Limit Logik (Angepasst für Druck) ---
            if not is_resource:
                # Statuswerte (Wetter, Prozent, etc.)
                
                if y_limit_max == 'auto':
                    # Zoomt auf den Bereich der Daten (z.B. 1010 bis 1015 hPa)
                    min_val = min(values)
                    max_val = max(values)
                    
                    # Kleiner Puffer oben und unten, damit Linie nicht am Rand klebt
                    puffer = (max_val - min_val) * 0.2 
                    if puffer < 1.0: puffer = 1.0 # Mindestpuffer
                    
                    self.ax.set_ylim(min_val - puffer, max_val + puffer)
                    
                elif y_limit_max is not None:
                    # Custom Max (z.B. Temp), aber Null-Linie behalten wenn sinnvoll
                    min_val = min(min(values), 0) 
                    max_val = max(max(values), y_limit_max)
                    puffer = (max_val - min_val) * 0.1
                    self.ax.set_ylim(min_val - puffer, max_val + puffer)
                else:
                    # Standard Prozent (0-100)
                    self.ax.set_ylim(0, 100.0)
            else:
                # Ressourcen (Immer Auto-Skalierung ab 0)
                min_val = min(values)
                max_val = max(values)
                puffer = (max_val - min_val) * 0.1
                if puffer < 10: puffer = 10 
                self.ax.set_ylim(max(0, min_val - puffer), max_val + puffer)
            
        else:
            # Leerer Graph (Initiale Ansicht)
            if not is_resource and y_limit_max == 'auto':
                 # Fallback für Druck wenn leer (z.B. Standard 1013 Bereich)
                 self.ax.set_ylim(980, 1040)
            elif not is_resource and y_limit_max:
                 self.ax.set_ylim(0, y_limit_max)
            else:
                 self.ax.set_ylim(0, 100)

        # Titel & Labels
        title_text = key_name.replace('_', ' ').capitalize()
        
        # Map interne Keys zu schönen Titeln
        title_map = {
            'temp': 'Temperatur',
            'app_temp': 'Gefühlte Temperatur',
            'precip': 'Niederschlag',
            'pressure': 'Luftdruck',
            'clouds': 'Bewölkung',
            'humidity': 'Luftfeuchtigkeit',
            'solar': 'Sonneneinstrahlung',
            'wind': 'Windgeschwindigkeit'
        }
        title_text = title_map.get(key_name, title_text)
        
        self.ax.set_title(f"Verlauf: {title_text}", fontdict={'fontweight': 'bold', 'fontsize': 12})
        
        if not is_resource:
            unit = ""
            if 'temp' in key_name: unit = " (°C)"
            elif key_name == 'pressure': unit = " (hPa)"
            elif key_name == 'wind': unit = " (km/h)"
            elif key_name == 'solar': unit = " (W/m²)"
            elif key_name == 'precip': unit = " (mm/h)"
            elif key_name in ['humidity', 'clouds']: unit = " (%)"
            
            self.ax.set_ylabel(f"Wert{unit}", fontdict={'fontsize': 10})
        else:
            self.ax.set_ylabel("Menge", fontdict={'fontsize': 10})
        
        self.ax.set_xlabel("Zeit (Minuten seit Start)", fontdict={'fontsize': 10})
        
        # X-Achse (Scrollendes Fenster)
        current_time_min = current_game_time_sec / 60.0
        timespan_min = active_timespan_sec / 60.0
        
        if current_time_min <= timespan_min:
            start_x = 0.0
            end_x = timespan_min
        else:
            start_x = current_time_min - timespan_min
            end_x = current_time_min

        self.ax.set_xlim(start_x, end_x)
        
        self.ax.grid(True, linestyle='--', linewidth=0.5, color=self.theme['BG_PRIMARY'], alpha=0.7)
        self.fig.tight_layout(pad=2.0)

        try:
            self.canvas.draw_idle()
        except Exception as e:
            print(f"Fehler beim Zeichnen des Plots: {e}")
