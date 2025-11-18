# DATEI: ui_manager.py
# GEÄNDERTE DATEI: ui_manager.py
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import time
from datetime import datetime
import os 

# Importiert die externen Fenster
from map_window import MapWindow

# Importiert den PlotManager
try:
    from plot_manager import PlotManager
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("WARNUNG: Matplotlib nicht gefunden. Diagramm-Feature wird deaktiviert.")

# Importiert die ausgelagerten Tab-Klassen
from ui_overview_tab import OverviewTab
from ui_building_tab import BuildingTab
from ui_balance_tab import BalanceTab
from ui_tribe_tab import TribeTab 
from ui_research_tab import ResearchTab 
from ui_weather_tab import WeatherTab # --- NEUER IMPORT ---
from ui_status_bar import StatusBar 


class UIManager:
    """
    Verwaltet die Erstellung, Aktualisierung und den Status 
    der Tkinter-GUI.
    """
    
    def __init__(self, game, handlers):
        self.game = game
        self.root = game.root
        self.theme = game.theme
        
        # Fügt sich selbst zu den Handlern hinzu
        handlers['ui'] = self
        self.handlers = handlers
        
        # --- GUI-Statusvariablen (Fenster) ---
        self.map_window_instance = None
        self.game_over_window = None 
        
        # --- PlotManager Instanzen ---
        plot_manager_balance = None
        plot_manager_tribe = None
        plot_manager_weather = None # --- NEU ---
        
        if MATPLOTLIB_AVAILABLE:
            plot_manager_balance = PlotManager(self.theme) 
            plot_manager_tribe = PlotManager(self.theme)
            plot_manager_weather = PlotManager(self.theme) # --- NEU ---
        else:
            self.root.withdraw() 
            messagebox.showwarning(
                "Fehlende Bibliothek",
                "Matplotlib wurde nicht gefunden. Das Diagramm-Feature wird deaktiviert."
            )
            self.root.deiconify() 

        self.status_bar = None
        
        # --- Tab-Initialisierung ---
        self.overview_tab = OverviewTab(game, self.handlers, self.theme)
        self.building_tab = BuildingTab(game, self.handlers, self.theme)
        self.tribe_tab = TribeTab(game, self.theme, plot_manager_tribe)
        self.balance_tab = BalanceTab(game, self.theme, plot_manager_balance)
        self.research_tab = ResearchTab(game, self.handlers, self.theme)
        
        # --- NEU: Wetter Tab ---
        self.weather_tab = WeatherTab(game, self.theme, plot_manager_weather)
        # -----------------------
        
        # --- GUI-Widgets (Log) ---
        self.log_text = None
        self.log_scrollbar = None

    
    def create_widgets(self):
        """Erstellt die gesamte Tkinter-GUI (Statusleiste + Notebook + Log)."""
        theme = self.theme 
        
        style = ttk.Style()
        style.theme_use('default') 
        
        # --- Styles ---
        
        # Spinbox Style (Custom Layout)
        style.element_create('game.Spinbox.field', 'from', 'default')
        style.layout('Game.TSpinbox', [
            ('Spinbox.field', {'sticky': 'nswe', 'children': [
                ('Spinbox.padding', {'sticky': 'nswe', 'children': [
                    ('Spinbox.innerbg', {'sticky': 'nswe', 'children': [
                        ('Spinbox.textarea', {'sticky': 'nswe'})
                    ]})
                ]})
            ]}),
            ('Spinbox.uparrow', {'side': 'right', 'sticky': 'ns'}),
            ('Spinbox.downarrow', {'side': 'right', 'sticky': 'ns'})
        ])
        style.configure('Game.TSpinbox', background=theme['BG_SECONDARY'], foreground=theme['TEXT_PRIMARY'], fieldbackground=theme['BG_WIDGET'], insertcolor=theme['TEXT_PRIMARY'], arrowcolor=theme['TEXT_PRIMARY'], arrowsize=10, bordercolor=theme['BG_PRIMARY'], lightcolor=theme['BG_SECONDARY'], darkcolor=theme['BG_SECONDARY'])
        style.map('Game.TSpinbox', fieldbackground=[('disabled', theme['BG_SECONDARY'])], foreground=[('disabled', theme['TEXT_SECONDARY'])])
        
        # Scale (Slider) Style
        style.configure('Game.Horizontal.TScale', background=theme['BG_SECONDARY'], troughcolor=theme['BG_WIDGET'], sliderthickness=15, bordercolor=theme['BG_SECONDARY'], lightcolor=theme['BTN_BG'], darkcolor=theme['BTN_BG'])
        style.map('Game.Horizontal.TScale', background=[('disabled', theme['BG_SECONDARY'])], troughcolor=[('disabled', theme['BG_WIDGET'])], sliderforeground=[('disabled', theme['BTN_BG'])], sliderbackground=[('disabled', theme['BTN_BG'])])

        # Scrollbar Style
        style.configure('Vertical.TScrollbar', background=theme['BTN_BG'], troughcolor=theme['BG_WIDGET'], arrowcolor=theme['TEXT_PRIMARY'])
        
        # Notebook (Tab) Style
        style.configure('TNotebook', background=theme['BG_PRIMARY'], borderwidth=0)
        style.configure('TNotebook.Tab', background=theme['BG_SECONDARY'], foreground=theme['TEXT_SECONDARY'], font=theme['FONT_BOLD'], padding=[10, 5], borderwidth=1, relief=tk.RAISED)
        style.map('TNotebook.Tab', background=[('selected', theme['BG_WIDGET']), ('active', theme['BTN_ACTIVE'])], foreground=[('selected', theme['TEXT_HEADER']), ('active', theme['BTN_FG'])])
        style.configure('TFrame', background=theme['BG_PRIMARY'])
        
        # Combobox Style
        style.configure('Tribe.TCombobox', fieldbackground=theme['BG_WIDGET'], foreground=theme['TEXT_PRIMARY'], background=theme['BG_SECONDARY'], arrowcolor=theme['TEXT_PRIMARY'], bordercolor=theme['BG_PRIMARY'], lightcolor=theme['BG_SECONDARY'], darkcolor=theme['BG_SECONDARY'], padding=5, font=theme['FONT_BOLD'])
        self.root.option_add('*TCombobox*Listbox*Background', theme['BG_WIDGET'])
        self.root.option_add('*TCombobox*Listbox*Foreground', theme['TEXT_PRIMARY'])
        self.root.option_add('*TCombobox*Listbox*selectBackground', theme['BTN_ACTIVE'])
        self.root.option_add('*TCombobox*Listbox*selectForeground', theme['BTN_FG'])
        
        # --- Haupt-Layout ---
        main_frame = tk.Frame(self.root, bg=theme['BG_PRIMARY'], padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Statusleiste (Oben)
        status_frame = tk.Frame(main_frame, bg=theme['BG_SECONDARY'], bd=1, relief=tk.RIDGE)
        status_frame.pack(side=tk.TOP, fill=tk.X, expand=False, pady=(0, 5))
        
        self.status_bar = StatusBar(status_frame, self.game, self.theme)
        
        # Log-Bereich (Unten)
        log_frame = tk.Frame(main_frame, bg=theme['BG_SECONDARY'], bd=2, relief=tk.RIDGE, padx=10, pady=10)
        log_frame.pack(side=tk.BOTTOM, fill=tk.X, expand=False, padx=0, pady=0) 
        
        tk.Label(log_frame, text="Spiel-Log", font=theme['FONT_HEADER'], fg=theme['TEXT_HEADER'], bg=theme['BG_SECONDARY']).pack(anchor="w")
        text_frame = tk.Frame(log_frame, bg=theme['BG_SECONDARY'])
        text_frame.pack(fill=tk.X, expand=True, pady=(5,0))
        self.log_scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, style='Vertical.TScrollbar')
        self.log_text = tk.Text(text_frame, height=8, state='disabled', yscrollcommand=self.log_scrollbar.set, wrap=tk.WORD, bg=theme['BG_WIDGET'], fg=theme['TEXT_PRIMARY'], font=theme['FONT_LOG'], borderwidth=2, relief=tk.SUNKEN, insertbackground=theme['TEXT_PRIMARY']) 
        self.log_scrollbar.config(command=self.log_text.yview)
        self.log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # --- Notebook (Mitte) ---
        self.notebook = ttk.Notebook(main_frame, style='TNotebook')
        self.notebook.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(5, 10))

        tab1 = ttk.Frame(self.notebook, style='TFrame', padding=0)
        tab2 = ttk.Frame(self.notebook, style='TFrame', padding=0)
        tab3 = ttk.Frame(self.notebook, style='TFrame', padding=0)
        tab4 = ttk.Frame(self.notebook, style='TFrame', padding=0)
        tab5 = ttk.Frame(self.notebook, style='TFrame', padding=0)
        tab6 = ttk.Frame(self.notebook, style='TFrame', padding=0) # --- NEU ---
        
        self.notebook.add(tab1, text=' Übersicht ')
        self.notebook.add(tab2, text=' Gebäude ') 
        self.notebook.add(tab3, text=' Forschung ') 
        self.notebook.add(tab4, text=' Stamm ') 
        self.notebook.add(tab5, text=' Waren ')
        self.notebook.add(tab6, text=' Wetter ') # --- NEU ---

        # Inhalte erstellen
        self.status_bar.create_widgets()
        self.overview_tab.create_widgets(tab1)
        self.building_tab.create_widgets(tab2)
        self.research_tab.create_widgets(tab3)
        self.tribe_tab.create_widgets(tab4)
        self.balance_tab.create_widgets(tab5)
        self.weather_tab.create_widgets(tab6) # --- NEU ---
        
        
    def update_labels(self):
        """Aktualisiert alle Labels in der GUI (wird von game_loop aufgerufen)."""
        if self.game.game_over: 
            return
            
        if not self.log_text:
            return
            
        try:
            if self.status_bar:
                self.status_bar.update()
                
            self.overview_tab.update()
            self.building_tab.update()
            self.research_tab.update()
            self.tribe_tab.update()
            self.balance_tab.update()
            self.weather_tab.update() # --- NEU ---
            
        except tk.TclError as e:
            if "invalid command name" not in str(e):
                print(f"TclError im UI-Update: {e}")
            self.game.game_over = True 
        except Exception as e:
            print(f"Fehler beim Aktualisieren der UI-Labels: {e}")
            
    # --- Interne Hilfsmethoden ---
    
    def trigger_plot_update(self, plot_times_min, plot_values, resource_name, timespan_sec, current_game_time_sec):
        if self.balance_tab:
            self.balance_tab.trigger_plot_update(plot_times_min, plot_values, resource_name, timespan_sec, current_game_time_sec)

    def trigger_tribe_plot_update(self, plot_times_min, plot_values, status_key, timespan_sec, current_game_time_sec):
        if self.tribe_tab:
            self.tribe_tab.trigger_plot_update(plot_times_min, plot_values, status_key, timespan_sec, current_game_time_sec)

    # --- NEU: Trigger für Wetter ---
    def trigger_weather_plot_update(self, plot_times_min, plot_values, status_key, timespan_sec, current_game_time_sec):
        if self.weather_tab:
            self.weather_tab.trigger_weather_plot_update(plot_times_min, plot_values, status_key, timespan_sec, current_game_time_sec)


    # --- UI-Aktionen (Fenster-Management) ---
    
    def open_map(self):
        """Öffnet das Kartenfenster (oder hebt es an)."""
        if self.map_window_instance is None or not self.map_window_instance.window.winfo_exists():
            self.map_window_instance = MapWindow(
                self.root, 
                self.game.map_manager, 
                self._on_map_close,
                self.handlers['map'].on_map_tile_selected, 
                self.handlers['map'].on_map_tile_hover,
                self.handlers['map'].on_map_tile_right_click 
            )
            self.add_to_log("Weltkarte geöffnet.")
        else:
            self.map_window_instance.window.lift() 
            
    def _on_map_close(self):
        """Callback, wenn das Kartenfenster geschlossen wird."""
        self.map_window_instance = None
        self.game.selection_mode = None 
        self.add_to_log("Weltkarte geschlossen.")
        
    def show_game_over_window(self, message):
        """Zeigt ein modales Game-Over-Fenster an."""
        if self.game_over_window is not None and self.game_over_window.winfo_exists():
            self.game_over_window.lift()
            return

        self.game_over_window = tk.Toplevel(self.root)
        self.game_over_window.title("Game Over")
        self.game_over_window.configure(bg=self.theme['BG_SECONDARY'])
        self.game_over_window.resizable(False, False)

        try:
            self.root.update_idletasks() 
            root_x = self.root.winfo_x()
            root_y = self.root.winfo_y()
            root_w = self.root.winfo_width()
            root_h = self.root.winfo_height()
            win_w = 300
            win_h = 150
            pos_x = root_x + (root_w // 2) - (win_w // 2)
            pos_y = root_y + (root_h // 2) - (win_h // 2)
            self.game_over_window.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        except tk.TclError:
            self.game_over_window.geometry("300x150")

        self.game_over_window.grab_set()
        self.game_over_window.protocol("WM_DELETE_WINDOW", self._on_game_over_close)
        self.game_over_window.transient(self.root)

        tk.Label(self.game_over_window, text="GAME OVER", font=self.theme['FONT_HEADER'], fg=self.theme['TEXT_HEADER'], bg=self.theme['BG_SECONDARY']).pack(pady=(20, 10))
        tk.Label(self.game_over_window, text=message, font=self.theme['FONT_NORMAL'], fg=self.theme['TEXT_PRIMARY'], bg=self.theme['BG_SECONDARY']).pack(pady=5)
        
        btn = tk.Button(self.game_over_window, text="Simulation beenden", command=self._on_game_over_close, font=self.theme['FONT_BOLD'], fg=self.theme['BTN_FG'], bg=self.theme['BTN_BG'], activebackground=self.theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
        btn.pack(pady=20)

    def _on_game_over_close(self):
        self.root.destroy()
    
    def add_to_log(self, message, level='DEFAULT'):
        """Fügt eine Nachricht zum GUI-Logfenster hinzu."""
        now = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{now}] {message}\n"
        
        if not self.log_text:
            # Falls Log noch nicht existiert (z.B. während Init), print als Fallback
            print(f"LOG (UI not ready): {log_entry}")
            return
            
        try:
            self.log_text.config(state='normal')
            self.log_text.insert(tk.END, log_entry)
            
            # Begrenzung der Log-Größe (Performance)
            line_count_str = self.log_text.index('end-1c')
            if line_count_str:
                try:
                    line_count = int(line_count_str.split('.')[0])
                    if line_count > 100:
                        self.log_text.delete("1.0", "2.0") 
                except (ValueError, tk.TclError):
                    pass 
            
            self.log_text.see(tk.END)
            self.log_text.config(state='disabled')
        except tk.TclError:
            print(f"LOG (UI destroyed): {log_entry}")

    def create_context_menu(self, parent):
        """Erstellt das Rechtsklick-Kontextmenü für die Karte."""
        menu = tk.Menu(parent, tearoff=0)
        menu.add_command(label="Alle Gruppen fusionieren", command=lambda: None) 
        menu.add_command(label="Alle Arbeiter zurückrufen", command=lambda: None)
        menu.add_separator()
        menu.add_command(label="Abbrechen", command=lambda: None) 
        
        # Dummy-Zustände (werden im MapHandler gesteuert)
        menu.entryconfig("Alle Gruppen fusionieren", state="disabled")
        menu.entryconfig("Alle Arbeiter zurückrufen", state="disabled")
        return menu
