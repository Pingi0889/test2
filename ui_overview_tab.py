# DATEI: ui_overview_tab.py
# GEÄNDERTE DATEI: ui_overview_tab.py
import tkinter as tk
from tkinter import ttk
import constants as const 

class OverviewTab:
    """
    Verwaltet die Erstellung und Aktualisierung aller Widgets 
    im "Übersicht"-Tab (Tab 1).
    """
    
    def __init__(self, game, handlers, theme):
        self.game = game
        self.handlers = handlers
        self.theme = theme
        
        # --- GUI-Variablen (Spinbox) ---
        self.nahrungssammler_assign_var = tk.StringVar(value='0') 
        self.nahrungssammler_assign_spinbox = None 
        self.holzsammler_assign_var = tk.StringVar(value='0') 
        self.holzsammler_assign_spinbox = None 
        self.steinsammler_assign_var = tk.StringVar(value='0') 
        self.steinsammler_assign_spinbox = None 
        
        # --- GUI-Widgets (Labels, etc.) ---
        self.nahrung_label = None
        self.lager_fruechte_label = None
        self.aeste_label = None
        self.staemme_label = None
        self.stein_label = None
        self.stammesmitglieder_label = None
        self.stammesmitglieder_frei_label = None
        
        # --- Gesundheits-Labels ---
        self.kranke_label = None
        self.verletzte_label = None
        
        self.map_button = None
        # self.research_button = None  <-- ENTFERNT
        
        self.nahrungssammler_label = None
        self.nahrungssammler_button = None
        self.nahrungssammler_entlassen_button = None
        self.nahrungssammler_sammelpunkt_button = None
        self.holzsammler_label = None
        self.holzsammler_button = None
        self.holzsammler_entlassen_button = None
        self.holzsammler_sammelpunkt_button = None
        self.steinsammler_label = None
        self.steinsammler_button = None
        self.steinsammler_entlassen_button = None
        self.steinsammler_sammelpunkt_button = None
        self.forscher_label = None
        self.forscher_button = None
        self.forscher_entlassen_button = None
        
        # --- Jäger (Initial unsichtbar) ---
        self.jaeger_label = None
        self.jaeger_button = None
        self.jaeger_entlassen_button = None
        
        # --- Zeit und Geschwindigkeit ---
        self.date_label = None
        self.time_of_day_label = None
        self.speed_buttons = {} 
        self.speed_slider = None
        self.speed_slider_var = tk.DoubleVar() 

    def create_widgets(self, parent_frame):
        """Erstellt den Inhalt des "Übersicht"-Tabs."""
        theme = self.theme
        game = self.game
        
        top_frame = tk.Frame(parent_frame, bg=theme['BG_PRIMARY'])
        top_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # --- 1. Spalte: Ressourcen & Bevölkerung ---
        col1 = tk.Frame(top_frame, bg=theme['BG_SECONDARY'], bd=2, relief=tk.RIDGE, padx=10, pady=10)
        col1.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10), anchor="n") 
        
        tk.Label(col1, text="Dein Lager", 
                 font=theme['FONT_HEADER'], fg=theme['TEXT_HEADER'], bg=theme['BG_SECONDARY']
        ).pack(pady=(0, 10), anchor="w")
        
        self.nahrung_label = tk.Label(col1, text="Nahrung: 0", 
                                       font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY'])
        self.nahrung_label.pack(anchor="w")
        
        self.lager_fruechte_label = tk.Label(col1, text="Früchte: 0/0", 
                                       font=theme['FONT_NORMAL'], fg=theme['TEXT_SECONDARY'], bg=theme['BG_SECONDARY'])
        self.lager_fruechte_label.pack(anchor="w", padx=(5,0), pady=(0, 5))
        
        self.aeste_label = tk.Label(col1, text="Äste: 0",
                                    font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY']) 
        self.aeste_label.pack(anchor="w", pady=(5, 0))  
        
        self.staemme_label = tk.Label(col1, text="Stämme: 0",
                                      font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY']) 
        self.staemme_label.pack(anchor="w", pady=(5, 0))
        
        self.stein_label = tk.Label(col1, text="Stein: 0",
                                    font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY'])
        self.stein_label.pack(anchor="w", pady=(5, 0)) 
        
        ttk.Separator(col1, orient='horizontal').pack(fill='x', pady=15, anchor="w")

        tk.Label(col1, text="Dein Stamm", 
                 font=theme['FONT_HEADER'], fg=theme['TEXT_HEADER'], bg=theme['BG_SECONDARY']
        ).pack(pady=(5, 10), anchor="w")
        
        self.stammesmitglieder_label = tk.Label(col1, text="Stamm: 10 (0 Kinder)", 
                                       font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY'])
        self.stammesmitglieder_label.pack(anchor="w")
        
        self.stammesmitglieder_frei_label = tk.Label(col1, text="Frei: 10", 
                                       font=theme['FONT_NORMAL'], fg=theme['TEXT_SECONDARY'], bg=theme['BG_SECONDARY'])
        self.stammesmitglieder_frei_label.pack(anchor="w", padx=(5,0), pady=(0, 5))
        
        # --- Gesundheits-Labels ---
        self.kranke_label = tk.Label(col1, text="Kranke: 0", 
                                       font=theme['FONT_NORMAL'], fg='#FF5722', bg=theme['BG_SECONDARY'])
        self.kranke_label.pack(anchor="w", padx=(5,0), pady=(0, 0))
        
        self.verletzte_label = tk.Label(col1, text="Verletzte: 0", 
                                       font=theme['FONT_NORMAL'], fg='#FFC107', bg=theme['BG_SECONDARY'])
        self.verletzte_label.pack(anchor="w", padx=(5,0), pady=(0, 5))
        
        ttk.Separator(col1, orient='horizontal').pack(fill='x', pady=15, anchor="w")
        
        # --- Zeit und Geschwindigkeit ---
        tk.Label(col1, text="Zeit & Simulation", 
                 font=theme['FONT_HEADER'], fg=theme['TEXT_HEADER'], bg=theme['BG_SECONDARY']
        ).pack(pady=(5, 10), anchor="w")
        
        self.date_label = tk.Label(col1, text="Jahr 1, Frühling (Tag 1)", 
                                   font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY'])
        self.date_label.pack(anchor="w")
        
        self.time_of_day_label = tk.Label(col1, text="Tageszeit: Tag", 
                                          font=theme['FONT_NORMAL'], fg=theme['TEXT_SECONDARY'], bg=theme['BG_SECONDARY'])
        self.time_of_day_label.pack(anchor="w", padx=(5,0), pady=(0, 10))
        
        # --- Geschwindigkeits-Steuerung ---
        
        tk.Label(col1, text="Spielgeschwindigkeit:", 
                 font=theme['FONT_BOLD'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY']
        ).pack(pady=(5, 2), anchor="w")
        
        speed_frame = tk.Frame(col1, bg=theme['BG_SECONDARY'])
        speed_frame.pack(fill=tk.X, pady=0)
        
        # 1. Pause-Button (links)
        pause_btn = tk.Button(speed_frame, text="||", 
                              command=self.handlers['action'].toggle_pause,
                              font=theme['FONT_BOLD'], 
                              fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                              activebackground=theme['BTN_ACTIVE'], 
                              relief=tk.RAISED, bd=2, 
                              padx=10)
        
        pause_btn.pack(side=tk.LEFT, padx=(0, 10), pady=(0,5), ipady=3) 
        self.speed_buttons['pause'] = pause_btn 

        # 2. Labels und Slider (rechts)
        slider_container = tk.Frame(speed_frame, bg=theme['BG_SECONDARY'])
        slider_container.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=(0,5))

        label_frame = tk.Frame(slider_container, bg=theme['BG_SECONDARY'])
        label_frame.pack(fill=tk.X)
        labels = ["--", "-", "o", "+", "++"]
        for i, label_text in enumerate(labels):
            tk.Label(label_frame, text=label_text, 
                     font=theme['FONT_NORMAL'], fg=theme['TEXT_SECONDARY'], bg=theme['BG_SECONDARY']
            ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        try:
            default_speed_index = const.SPEED_LEVEL_KEYS.index('normal')
        except (ValueError, AttributeError):
            default_speed_index = 2 
        
        self.speed_slider_var.set(float(default_speed_index))

        self.speed_slider = ttk.Scale(
            slider_container, 
            from_=0, 
            to=len(const.SPEED_LEVEL_KEYS) - 1,
            orient=tk.HORIZONTAL,
            variable=self.speed_slider_var,
            command=self._on_slider_drag_snap, 
            style='Game.Horizontal.TScale'
        )
        self.speed_slider.bind("<ButtonRelease-1>", self._on_slider_release) 
        
        self.speed_slider.pack(fill=tk.X, expand=True, pady=(0, 5))
        
        ttk.Separator(col1, orient='horizontal').pack(fill='x', pady=15, anchor="w")
        
        self.map_button = tk.Button(col1, text="Weltkarte anzeigen", command=self.handlers['ui'].open_map,
                                    font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'], 
                                    activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
        self.map_button.pack(anchor="w", pady=5, fill='x') 
        
        # --- BUTTON ENTFERNT ---
        # self.research_button = tk.Button(...) 
        # self.research_button.pack(...)

        # --- 2. Spalte: "Stamm Zuweisen" ---
        col2 = tk.Frame(top_frame, bg=theme['BG_SECONDARY'], bd=2, relief=tk.RIDGE, padx=10, pady=10)
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=0)
        
        col2.grid_columnconfigure(0, weight=1) 
        col2.grid_columnconfigure(1, weight=0)
        col2.grid_columnconfigure(2, weight=0)
        col2.grid_columnconfigure(3, weight=0)
        col2.grid_columnconfigure(4, weight=0)
        
        tk.Label(col2, text="Stamm Zuweisen", 
                 font=theme['FONT_HEADER'], fg=theme['TEXT_HEADER'], bg=theme['BG_SECONDARY']
        ).grid(row=0, column=0, columnspan=5, pady=(0, 10), sticky="w")
        
        # --- Nahrungssammler-Zeile (Row 1) ---
        self.nahrungssammler_label = tk.Label(col2, text="Nahrungssammler: 0 (0 frei)", 
                                     font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY'])
        self.nahrungssammler_label.grid(row=1, column=0, sticky="w", pady=5)
        self.nahrungssammler_button = tk.Button(col2, text="Rekrutieren", command=self.handlers['action'].rekrutiere_nahrungssammler,
                                       font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                       activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
        self.nahrungssammler_button.grid(row=1, column=1, sticky="e", padx=(10,5))
        self.nahrungssammler_entlassen_button = tk.Button(col2, text="Entlassen", command=self.handlers['action'].entlasse_nahrungssammler,
                                       font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                       activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
        self.nahrungssammler_entlassen_button.grid(row=1, column=2, sticky="e")
        self.nahrungssammler_sammelpunkt_button = tk.Button(col2, text="Zuweisen", command=self.handlers['map'].start_nahrungssammler_selection,
                                                        font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                                        activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
        self.nahrungssammler_sammelpunkt_button.grid(row=1, column=3, sticky="e", padx=(10, 5))
        self.nahrungssammler_assign_spinbox = ttk.Spinbox(
            col2, from_=0, to=0, textvariable=self.nahrungssammler_assign_var, width=5, wrap=True,
            font=theme['FONT_NORMAL'], style='Game.TSpinbox'
        )
        self.nahrungssammler_assign_spinbox.grid(row=1, column=4, sticky="e")
        
        # --- Holzsammler-Zeile (Row 2) ---
        self.holzsammler_label = tk.Label(col2, text="Holzsammler: 0 (0 frei)",
                                          font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY'])
        self.holzsammler_label.grid(row=2, column=0, sticky="w", pady=5)
        self.holzsammler_button = tk.Button(col2, text="Rekrutieren", command=self.handlers['action'].rekrutiere_holzsammler,
                                            font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                            activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
        self.holzsammler_button.grid(row=2, column=1, sticky="e", padx=(10,5))
        self.holzsammler_entlassen_button = tk.Button(col2, text="Entlassen", command=self.handlers['action'].entlasse_holzsammler,
                                            font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                            activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
        self.holzsammler_entlassen_button.grid(row=2, column=2, sticky="e")
        self.holzsammler_sammelpunkt_button = tk.Button(col2, text="Zuweisen", command=self.handlers['map'].start_holzsammler_selection,
                                                        font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                                        activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
        self.holzsammler_sammelpunkt_button.grid(row=2, column=3, sticky="e", padx=(10, 5))
        self.holzsammler_assign_spinbox = ttk.Spinbox(
            col2, from_=0, to=0, textvariable=self.holzsammler_assign_var, width=5, wrap=True,
            font=theme['FONT_NORMAL'], style='Game.TSpinbox'
        )
        self.holzsammler_assign_spinbox.grid(row=2, column=4, sticky="e")
        
        # --- Steinsammler-Zeile (Row 3) ---
        self.steinsammler_label = tk.Label(col2, text="Steinsammler: 0 (0 frei)",
                                           font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY']) 
        self.steinsammler_label.grid(row=3, column=0, sticky="w", pady=5)
        self.steinsammler_button = tk.Button(col2, text="Rekrutieren", command=self.handlers['action'].rekrutiere_steinsammler,
                                             font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                             activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5) 
        self.steinsammler_button.grid(row=3, column=1, sticky="e", padx=(10,5))
        self.steinsammler_entlassen_button = tk.Button(col2, text="Entlassen", command=self.handlers['action'].entlasse_steinsammler,
                                             font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                             activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5) 
        self.steinsammler_entlassen_button.grid(row=3, column=2, sticky="e")
        self.steinsammler_sammelpunkt_button = tk.Button(col2, text="Zuweisen", command=self.handlers['map'].start_steinsammler_selection,
                                                         font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                                         activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5) 
        self.steinsammler_sammelpunkt_button.grid(row=3, column=3, sticky="e", padx=(10, 5))
        self.steinsammler_assign_spinbox = ttk.Spinbox( 
            col2, from_=0, to=0, textvariable=self.steinsammler_assign_var, width=5, wrap=True,
            font=theme['FONT_NORMAL'], style='Game.TSpinbox'
        )
        self.steinsammler_assign_spinbox.grid(row=3, column=4, sticky="e")

        # --- Forscher-Zeile (Row 4) ---
        self.forscher_label = tk.Label(col2, text="Forscher: 0 (0 frei)",
                                       font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY']) 
        self.forscher_label.grid(row=4, column=0, sticky="w", pady=5)
        self.forscher_button = tk.Button(col2, text="Rekrutieren", command=self.handlers['action'].rekrutiere_forscher,
                                         font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                         activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5) 
        self.forscher_button.grid(row=4, column=1, sticky="e", padx=(10,5))
        self.forscher_entlassen_button = tk.Button(col2, text="Entlassen", command=self.handlers['action'].entlasse_forscher,
                                         font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                         activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5) 
        self.forscher_entlassen_button.grid(row=4, column=2, sticky="e")
        
        # --- Jäger-Zeile (Row 5) - Initial Hidden ---
        self.jaeger_label = tk.Label(col2, text="Jäger: 0 (0 frei)",
                                       font=theme['FONT_NORMAL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY']) 
        
        self.jaeger_button = tk.Button(col2, text="Rekrutieren", command=self.handlers['action'].rekrutiere_jaeger,
                                         font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                         activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5) 
        
        self.jaeger_entlassen_button = tk.Button(col2, text="Entlassen", command=self.handlers['action'].entlasse_jaeger,
                                         font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                         activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5) 
        
        # Nur anzeigen, wenn freigeschaltet
        if game.jaeger_unlocked:
            self.jaeger_label.grid(row=5, column=0, sticky="w", pady=5)
            self.jaeger_button.grid(row=5, column=1, sticky="e", padx=(10,5))
            self.jaeger_entlassen_button.grid(row=5, column=2, sticky="e")

    def _on_slider_drag_snap(self, value_str):
        """
        Wird KONTINUIERLICH während des Ziehens aufgerufen.
        Rundet den Wert VISUELL auf die nächste ganze Zahl.
        """
        try:
            if not value_str:
                return
            rounded_value = round(float(value_str))
            self.speed_slider_var.set(float(rounded_value))
        except ValueError:
            pass 

    def _on_slider_release(self, event):
        """
        Wird aufgerufen, wenn die Maustaste über dem Slider losgelassen wird.
        Sendet den (jetzt bereits gerundeten) Wert an den ActionHandler.
        """
        value = self.speed_slider_var.get()
        self.handlers['action'].set_speed_from_slider(value)

    def update(self):
        """Aktualisiert alle Labels und Widgets in diesem Tab."""
        theme = self.theme
        game = self.game
        
        # --- 1. Spalte (Lager & Stamm) ---
        nahrung_display = max(0.0, game.nahrung)
        self.nahrung_label.config(text=f"Nahrung: {int(nahrung_display)}")
        
        if game.nahrung < 0:
            self.nahrung_label.config(fg='#FF5722') # Warnfarbe Rot
        else:
            self.nahrung_label.config(fg=theme['TEXT_PRIMARY'])

        self.lager_fruechte_label.config(text=f"Früchte: {int(game.lager_tile_data.current_fruchtbestand)}/{int(game.lager_tile_data.max_fruchtbestand)}")
        self.aeste_label.config(text=f"Äste: {int(game.aeste)}")
        self.staemme_label.config(text=f"Stämme: {int(game.staemme)}")
        self.stein_label.config(text=f"Stein: {int(game.stein)}")
        
        total_erwachsene = game.get_total_stammesmitglieder_erwachsen()
        self.stammesmitglieder_label.config(text=f"Stamm: {total_erwachsene} ({game.kinder_total} Kinder)")
        self.stammesmitglieder_frei_label.config(text=f"Frei: {game.stammesmitglieder_frei}")
        
        # --- Gesundheits-Labels ---
        self.kranke_label.config(text=f"Kranke: {game.kranke_mitglieder}")
        self.verletzte_label.config(text=f"Verletzte: {game.verletzte_mitglieder}")
        
        if game.kranke_mitglieder > 0:
            self.kranke_label.pack(anchor="w", padx=(5,0), pady=(0, 0))
        else:
            self.kranke_label.pack_forget()
            
        if game.verletzte_mitglieder > 0:
            self.verletzte_label.pack(anchor="w", padx=(5,0), pady=(0, 5))
        else:
            self.verletzte_label.pack_forget()
        
        # --- Zeit-Labels ---
        time_strings = game.time_manager.get_display_strings()
        self.date_label.config(text=time_strings['date'])
        self.time_of_day_label.config(text=time_strings['time_of_day']) 
        
        # --- Geschwindigkeits-Steuerung ---
        self._update_speed_controls()
        
        # --- 2. Spalte (Zuweisungen) ---
        
        # Nahrungssammler
        nahrung_status = game.get_role_status_breakdown("nahrung")
        self.nahrungssammler_label.config(text=f"Nahrungssammler: {nahrung_status}")
        self.nahrungssammler_assign_spinbox.config(to=game.unassigned_nahrungssammler)
        self.nahrungssammler_sammelpunkt_button.config(state=tk.NORMAL if game.unassigned_nahrungssammler > 0 else tk.DISABLED)
        
        # Holzsammler
        holz_status = game.get_role_status_breakdown("holz")
        self.holzsammler_label.config(text=f"Holzsammler: {holz_status}")
        self.holzsammler_assign_spinbox.config(to=game.unassigned_holzsammler)
        self.holzsammler_sammelpunkt_button.config(state=tk.NORMAL if game.unassigned_holzsammler > 0 else tk.DISABLED)
        
        # Steinsammler
        stein_status = game.get_role_status_breakdown("stein")
        self.steinsammler_label.config(text=f"Steinsammler: {stein_status}")
        self.steinsammler_assign_spinbox.config(to=game.unassigned_steinsammler)
        self.steinsammler_sammelpunkt_button.config(state=tk.NORMAL if game.unassigned_steinsammler > 0 else tk.DISABLED)
        
        # Forscher
        forscher_status = game.get_role_status_breakdown("forscher")
        self.forscher_label.config(text=f"Forscher: {forscher_status}")

        # Jäger - Sichtbarkeit und Update steuern
        if game.jaeger_unlocked:
            # Falls noch nicht angezeigt, grid hinzufügen
            if not self.jaeger_label.winfo_viewable():
                self.jaeger_label.grid(row=5, column=0, sticky="w", pady=5)
                self.jaeger_button.grid(row=5, column=1, sticky="e", padx=(10,5))
                self.jaeger_entlassen_button.grid(row=5, column=2, sticky="e")
            
            # Inhalt aktualisieren
            jaeger_status = game.get_role_status_breakdown("jaeger")
            self.jaeger_label.config(text=f"Jäger: {jaeger_status}")
            self.jaeger_button.config(state=tk.NORMAL if game.stammesmitglieder_frei > 0 else tk.DISABLED)
            self.jaeger_entlassen_button.config(state=tk.NORMAL if game.jaeger > 0 else tk.DISABLED)
        else:
            # Falls angezeigt, wieder verstecken
            if self.jaeger_label.winfo_viewable():
                self.jaeger_label.grid_remove()
                self.jaeger_button.grid_remove()
                self.jaeger_entlassen_button.grid_remove()


        # Buttons (Deaktivieren/Aktivieren) Standard
        self.nahrungssammler_button.config(state=tk.NORMAL if game.stammesmitglieder_frei > 0 else tk.DISABLED)
        self.holzsammler_button.config(state=tk.NORMAL if game.stammesmitglieder_frei > 0 else tk.DISABLED)
        self.steinsammler_button.config(state=tk.NORMAL if game.stammesmitglieder_frei > 0 else tk.DISABLED)
        self.forscher_button.config(state=tk.NORMAL if game.stammesmitglieder_frei > 0 else tk.DISABLED)
        
        self.nahrungssammler_entlassen_button.config(state=tk.NORMAL if game.unassigned_nahrungssammler > 0 else tk.DISABLED)
        self.holzsammler_entlassen_button.config(state=tk.NORMAL if game.unassigned_holzsammler > 0 else tk.DISABLED)
        self.steinsammler_entlassen_button.config(state=tk.NORMAL if game.unassigned_steinsammler > 0 else tk.DISABLED)
        self.forscher_entlassen_button.config(state=tk.NORMAL if game.unassigned_forscher > 0 else tk.DISABLED)

    def _update_speed_controls(self):
        """
        Aktualisiert den Status des Pause-Buttons und des Sliders.
        """
        theme = self.theme
        
        if not self.speed_slider or 'pause' not in self.speed_buttons:
            return
            
        pause_button = self.speed_buttons['pause']
        
        if self.game.current_speed_level == 'pause':
            self.speed_slider.config(state=tk.DISABLED)
            pause_button.config(
                text="▶", 
                relief=tk.RAISED,
                bg=theme['BTN_BG'],
                fg=theme['BTN_FG']
            )
        else:
            self.speed_slider.config(state=tk.NORMAL)
            pause_button.config(
                text="||", 
                relief=tk.RAISED,
                bg=theme['BTN_BG'],
                fg=theme['BTN_FG']
            )
