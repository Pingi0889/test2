# DATEI: ui_balance_tab.py
# GEÄNDERTE DATEI: ui_balance_tab.py

import tkinter as tk
from tkinter import ttk

# HINWEIS: plot_manager wird vom UIManager injiziert
# from plot_manager import PlotManager

class BalanceTab:
    
    # Zeiträume für den Plot (in Sekunden)
    PLOT_TIMESPAN_OPTIONS_SEC = {
        "5 Min": 300,
        "30 Min": 1800,
        "1 Stunde": 3600,
        "5 Stunden": 18000,
        "Max": 36000 # 10 Stunden
    }
    
    def __init__(self, game, theme, plot_manager):
        self.game = game
        self.theme = theme
        self.plot_manager = plot_manager
        
        self.active_balance_tab = "nahrung"
        self.active_plot_timespan_sec = 300 # Default 5 Min
        
        self.balance_buttons = {}
        self.plot_timespan_buttons = {}

    def create_widgets(self, parent_frame):
        
        # 1. Haupt-Container
        main_frame = ttk.Frame(parent_frame, style="Secondary.TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        main_frame.grid_rowconfigure(2, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)

        # 2. Button-Leiste (Nahrung, Äste, etc.)
        button_frame = ttk.Frame(main_frame, style="Secondary.TFrame")
        button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        resources_to_show = [
            ("nahrung", "Nahrung"),
            ("aeste", "Äste"),
            ("staemme", "Stämme"),
            ("stein", "Stein")
        ]
        
        for i, (key, text) in enumerate(resources_to_show):
            btn = ttk.Button(
                button_frame, 
                text=text, 
                style="Bilanz.TButton",
                command=lambda k=key: self._switch_balance_view(k)
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
            self.balance_buttons[key] = btn
            
        # 3. Detail-Frame (wird dynamisch befüllt)
        self.detail_frame = ttk.Frame(main_frame, style="Secondary.TFrame")
        self.detail_frame.grid(row=1, column=0, sticky="ew")
        
        # Initialansicht erstellen (Nahrung)
        self._create_nahrung_details(self.detail_frame)
        self._create_generic_details(self.detail_frame, "aeste")
        self._create_generic_details(self.detail_frame, "staemme")
        self._create_generic_details(self.detail_frame, "stein")
        
        # 4. Plot-Container
        plot_container = ttk.Frame(main_frame, style="Primary.TFrame", relief=tk.SUNKEN)
        plot_container.grid(row=2, column=0, sticky="nsew", pady=(10, 0))
        
        plot_container.grid_rowconfigure(0, weight=1)
        plot_container.grid_columnconfigure(0, weight=1)
        
        # 4a. Plot-Frame (für den Graphen)
        plot_frame = ttk.Frame(plot_container)
        plot_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # Matplotlib-Plot einbetten
        # --- KORREKTUR: Prüfen, ob PlotManager existiert ---
        if self.plot_manager:
            self.plot_manager.embed_plot(plot_frame)
        else:
            ttk.Label(plot_frame, text="Plot-Feature (matplotlib) nicht verfügbar.", style="Warn.TLabel").pack(padx=10, pady=10)
        # --- ENDE KORREKTUR ---
        
        # 4b. Plot-Button-Leiste (Zeiträume)
        plot_button_frame = ttk.Frame(plot_container, style="Primary.TFrame")
        plot_button_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=(0, 5))
        
        for text, seconds in self.PLOT_TIMESPAN_OPTIONS_SEC.items():
            btn = ttk.Button(
                plot_button_frame, 
                text=text, 
                style="Bilanz.TButton",
                command=lambda s=seconds: self._set_plot_timespan(s)
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
            self.plot_timespan_buttons[seconds] = btn

        # Initial-Zustand setzen
        self._switch_balance_view("nahrung")
        self._set_plot_timespan(self.active_plot_timespan_sec)

    def _create_nahrung_details(self, parent):
        self.nahrung_detail_frame = ttk.Frame(parent, style="Secondary.TFrame")
        
        # --- Produktion ---
        prod_frame = ttk.LabelFrame(self.nahrung_detail_frame, text="Produktion (/min)", style="Secondary.TLabelframe")
        prod_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.prod_passiv_label = self._create_detail_row(prod_frame, "Passiv (Lager):")
        self.prod_aktiv_label = self._create_detail_row(prod_frame, "Aktiv (Sammler):")
        
        ttk.Separator(prod_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        self.prod_total_label = self._create_detail_row(prod_frame, "Gesamt:", is_total=True)

        # --- Verbrauch ---
        verb_frame = ttk.LabelFrame(self.nahrung_detail_frame, text="Verbrauch (/min)", style="Secondary.TLabelframe")
        verb_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.verb_frei_label = self._create_detail_row(verb_frame, "Freie Mitglieder:")
        self.verb_sammler_inaktiv_label = self._create_detail_row(verb_frame, "Untätige Sammler:")
        self.verb_sammler_aktiv_label = self._create_detail_row(verb_frame, "Aktive Sammler:")
        
        # --- KORREKTUR: Aufgeteilte Forscher-Labels ---
        self.verb_forscher_untatig_label = self._create_detail_row(verb_frame, "Forscher (Untätig):")
        self.verb_forscher_aktiv_label = self._create_detail_row(verb_frame, "Forscher (Aktiv):")
        # --- ENDE KORREKTUR ---
        
        # --- GEÄNDERT: Jäger Label initial erstellen, aber wir steuern Sichtbarkeit beim Update ---
        self.verb_jaeger_label_frame = None # Um den Frame zu speichern, falls wir ihn pack_forgetten wollen
        # Wir erstellen es normal, die Steuerung erfolgt in update()
        self.verb_jaeger_label, self.verb_jaeger_frame = self._create_detail_row(verb_frame, "Jäger:", return_frame=True)

        self.verb_gebaeude_label = self._create_detail_row(verb_frame, "Gebäude:")
        self.verb_kinder_label = self._create_detail_row(verb_frame, "Kinder:")
        
        # NEU: Gesundheit
        self.verb_kranke_label = self._create_detail_row(verb_frame, "Kranke:", 'WARN')
        self.verb_verletzte_label = self._create_detail_row(verb_frame, "Verletzte:", 'WARN')
        
        self.verbrauch_verderb_label = self._create_detail_row(verb_frame, "Verderb:", 'WARN')
        
        ttk.Separator(verb_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        self.verb_total_label = self._create_detail_row(verb_frame, "Gesamt:", is_total=True)
        
        # --- Netto ---
        netto_frame = ttk.LabelFrame(self.nahrung_detail_frame, text="Bilanz (/min)", style="Secondary.TLabelframe")
        netto_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.netto_nahrung_label = self._create_detail_row(netto_frame, "Netto (Gefiltert):", is_total=True)

    def _create_generic_details(self, parent, resource_key):
        frame = ttk.Frame(parent, style="Secondary.TFrame")
        
        # --- Produktion ---
        prod_frame = ttk.LabelFrame(frame, text="Produktion (/min)", style="Secondary.TLabelframe")
        prod_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        prod_label = self._create_detail_row(prod_frame, "Aktiv (Sammler):", is_total=True)

        # --- Verbrauch ---
        verb_frame = ttk.LabelFrame(frame, text="Verbrauch (/min)", style="Secondary.TLabelframe")
        verb_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        verb_label = self._create_detail_row(verb_frame, "Verbrauch (Gebäude/Forschung):", is_total=True)
        
        # --- Netto ---
        netto_frame = ttk.LabelFrame(frame, text="Bilanz (/min)", style="Secondary.TLabelframe")
        netto_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        netto_label = self._create_detail_row(netto_frame, "Netto (Gefiltert):", is_total=True)
        
        # Speichern der Referenzen
        setattr(self, f"{resource_key}_detail_frame", frame)
        setattr(self, f"{resource_key}_prod_label", prod_label)
        setattr(self, f"{resource_key}_verb_label", verb_label)
        setattr(self, f"{resource_key}_netto_label", netto_label)

    def _create_detail_row(self, parent, text, style_prefix=None, is_total=False, return_frame=False):
        row_frame = ttk.Frame(parent, style="Secondary.TFrame")
        row_frame.pack(fill=tk.X, pady=1)
        
        label_text = ttk.Label(row_frame, text=text, style="Secondary.TLabel", anchor="w")
        label_text.pack(side=tk.LEFT)
        
        style = "Secondary.TLabel"
        if is_total:
            style = "BoldSecondary.TLabel"
        elif style_prefix:
            style = f"{style_prefix}.TLabel" # z.B. Warn.TLabel
            
        label_value = ttk.Label(row_frame, text="0.0", style=style, anchor="e")
        label_value.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        if return_frame:
            return label_value, row_frame
        return label_value

    def update(self):
        """Aktualisiert die Labels basierend auf dem aktiven Tab."""
        
        # --- GEÄNDERT: Holt Statistiken vom StatsManager ---
        stats = self.game.stats_manager.nahrung_verbrauch_stats
        gefilterte_raten_min = {k: v * 60 for k, v in self.game.stats_manager.gefilterte_raten_sec.items()}
        # --- ENDE ÄNDERUNG ---

        if self.active_balance_tab == "nahrung":
            
            # Produktion
            prod_passiv = stats.get('produktion_passiv', 0) * 60
            prod_aktiv = sum(g.current_production_rate_sec * 60 for g in self.game.worker_groups if g.resource_type == 'food')
            prod_total = prod_passiv + prod_aktiv
            
            self.prod_passiv_label.config(text=f"{prod_passiv:+.1f}")
            self.prod_aktiv_label.config(text=f"{prod_aktiv:+.1f}")
            self.prod_total_label.config(text=f"{prod_total:+.1f}", style=self._get_style_for_value(prod_total, is_total=True, is_prod=True))
            
            # Verbrauch
            v_frei = stats.get('frei', 0) * 60
            v_sammler_inaktiv = stats.get('sammler_inaktiv', 0) * 60
            v_sammler_aktiv = stats.get('sammler_aktiv', 0) * 60
            v_jaeger = stats.get('jaeger', 0) * 60
            
            # --- KORREKTUR: Aufgeteilte Forscher-Werte ---
            v_forscher_untatig = stats.get('forscher_untatig', 0) * 60
            v_forscher_aktiv = stats.get('forscher_aktiv', 0) * 60
            # --- ENDE KORREKTUR ---
            
            v_gebaeude = stats.get('gebaeude', 0) * 60
            v_kinder = stats.get('kinder', 0) * 60
            v_verderb = stats.get('verderb', 0) * 60
            v_kranke = stats.get('kranke', 0) * 60
            v_verletzte = stats.get('verletzte', 0) * 60
            
            v_total = stats.get('total_verbrauch_stamm', 0) * 60 + v_verderb

            self.verb_frei_label.config(text=f"{-v_frei:.1f}")
            self.verb_sammler_inaktiv_label.config(text=f"{-v_sammler_inaktiv:.1f}")
            self.verb_sammler_aktiv_label.config(text=f"{-v_sammler_aktiv:.1f}")
            
            # --- GEÄNDERT: Sichtbarkeit Jäger ---
            if self.game.jaeger_unlocked:
                if not self.verb_jaeger_frame.winfo_viewable():
                    self.verb_jaeger_frame.pack(fill=tk.X, pady=1, after=self.verb_sammler_aktiv_label.master) # Versuch, die Position zu halten, ist schwierig mit pack. Einfach ans Ende oder sichtbar machen.
                    # Besser: Wir packen alle neu oder akzeptieren, dass es unten dran hängt. 
                    # Da 'pack' die Reihenfolge bestimmt, wäre 'grid' besser für feste Positionen.
                    # Workaround: Wir lassen es wo es ist, pack_forget nur wenn unsichtbar.
                    pass # Es ist da, wenn wir es nicht verstecken.
                self.verb_jaeger_label.config(text=f"{-v_jaeger:.1f}")
            else:
                if self.verb_jaeger_frame.winfo_viewable():
                    self.verb_jaeger_frame.pack_forget()
            # ------------------------------------
            
            # --- KORREKTUR: Aufgeteilte Forscher-Labels ---
            self.verb_forscher_untatig_label.config(text=f"{-v_forscher_untatig:.1f}")
            self.verb_forscher_aktiv_label.config(text=f"{-v_forscher_aktiv:.1f}")
            # --- ENDE KORREKTUR ---

            self.verb_gebaeude_label.config(text=f"{-v_gebaeude:.1f}")
            self.verb_kinder_label.config(text=f"{-v_kinder:.1f}")
            self.verbrauch_verderb_label.config(text=f"{-v_verderb:.1f}")
            self.verb_kranke_label.config(text=f"{-v_kranke:.1f}", style=self._get_style_for_value(-v_kranke, style_prefix='WARN'))
            self.verb_verletzte_label.config(text=f"{-v_verletzte:.1f}", style=self._get_style_for_value(-v_verletzte, style_prefix='WARN'))
            
            self.verb_total_label.config(text=f"{-v_total:.1f}", style="BoldWarn.TLabel") # Verbrauch ist immer "schlecht"

            # Netto
            netto = gefilterte_raten_min.get('nahrung', 0)
            self.netto_nahrung_label.config(text=f"{netto:+.1f}", style=self._get_style_for_value(netto, is_total=True))

        else:
            # Generische Tabs (Äste, Stämme, Stein)
            key = self.active_balance_tab
            
            prod_label = getattr(self, f"{key}_prod_label", None)
            verb_label = getattr(self, f"{key}_verb_label", None)
            netto_label = getattr(self, f"{key}_netto_label", None)
            
            if not all([prod_label, verb_label, netto_label]):
                return
                
            # Produktion (Nur aktive Sammler)
            prod_aktiv = sum(g.current_production_rate_sec * 60 for g in self.game.worker_groups if g.resource_type == key)
            prod_label.config(text=f"{prod_aktiv:+.1f}", style=self._get_style_for_value(prod_aktiv, is_total=True, is_prod=True))
            
            # Verbrauch (TODO: Implementieren, wenn Gebäude/Forschung Kosten haben)
            verb_total = 0.0 
            verb_label.config(text=f"{-verb_total:.1f}", style="BoldWarn.TLabel")
            
            # Netto
            netto = gefilterte_raten_min.get(key, 0)
            netto_label.config(text=f"{netto:+.1f}", style=self._get_style_for_value(netto, is_total=True))

    def trigger_plot_update(self, plot_times, plot_values, resource_name, timespan_sec, current_game_time_sec):
        """Wird vom UIManager aufgerufen, um die Daten an den PlotManager zu senden."""
        # --- KORREKTUR: Prüfen, ob PlotManager existiert ---
        if not self.plot_manager:
            return
            
        self.plot_manager.update_plot(
            plot_times,
            plot_values,
            resource_name,
            timespan_sec,
            current_game_time_sec,
            is_resource=True # Bilanz-Tab zeigt *immer* Ressourcen
        )

    def _switch_balance_view(self, new_view):
        self.active_balance_tab = new_view
        
        # Alle Detail-Frames ausblenden
        self.nahrung_detail_frame.pack_forget()
        getattr(self, "aeste_detail_frame").pack_forget()
        getattr(self, "staemme_detail_frame").pack_forget()
        getattr(self, "stein_detail_frame").pack_forget()
        
        # Richtigen Frame einblenden
        frame_to_show = getattr(self, f"{new_view}_detail_frame", self.nahrung_detail_frame)
        frame_to_show.pack(fill=tk.X, expand=True)

        self._update_balance_button_styles()
        self.update() # Labels sofort aktualisieren
        
        # Plot-Update anstoßen
        # --- GEÄNDERT: Ruft StatsManager auf ---
        self.game.stats_manager.trigger_plot_update()

    def _set_plot_timespan(self, seconds):
        self.active_plot_timespan_sec = seconds
        self._update_plot_button_styles()
        
        # Plot-Update anstoßen
        # --- GEÄNDERT: Ruft StatsManager auf ---
        self.game.stats_manager.trigger_plot_update()

    def _update_balance_button_styles(self):
        for key, btn in self.balance_buttons.items():
            if key == self.active_balance_tab:
                btn.config(style="ActiveBilanz.TButton")
            else:
                btn.config(style="Bilanz.TButton")
                
    def _update_plot_button_styles(self):
        for seconds, btn in self.plot_timespan_buttons.items():
            if seconds == self.active_plot_timespan_sec:
                btn.config(style="ActiveBilanz.TButton")
            else:
                btn.config(style="Bilanz.TButton")

    def _get_style_for_value(self, value, is_total=False, is_prod=False, style_prefix=None):
        """Wählt einen Text-Stil basierend auf dem Wert (Positiv/Negativ/Null)."""
        
        base_style = "Secondary.TLabel"
        if is_total:
            base_style = "BoldSecondary.TLabel"
        
        # Wenn ein spezifischer Präfix (z.B. 'WARN') gegeben ist
        if style_prefix:
            if value != 0:
                return f"{style_prefix}.TLabel"
            else:
                return base_style # Bei 0.0 Standard-Stil

        # Standard-Logik (Grün/Rot/Standard)
        if value > 0.001:
            return "Good.TLabel" if not is_total else "BoldGood.TLabel"
        elif value < -0.001:
            # Produktion kann nicht negativ sein, aber Bilanz schon
            if is_prod:
                return base_style
            return "Warn.TLabel" if not is_total else "BoldWarn.TLabel"
        else:
            return base_style
