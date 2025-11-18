# DATEI: ui_tribe_tab.py
# GEÄNDERTE DATEI: ui_tribe_tab.py
import tkinter as tk
from tkinter import ttk
import constants as const
from functools import partial 

# Importiere die Display Names
from constants import ROLE_DISPLAY_NAMES

# --- Tooltip-Klasse (bleibt unverändert) ---
class Tooltip:
    def __init__(self, widget, text, theme, wraplength=450):
        self.widget = widget
        self.text = text
        self.theme = theme
        self.wraplength = wraplength
        self.tooltip_window = None
        
        self.widget.bind("<Enter>", self._show_tooltip)
        self.widget.bind("<Leave>", self._hide_tooltip)

    def _show_tooltip(self, event=None):
        if self.tooltip_window:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        self.tooltip_window = tk.Toplevel(self.widget)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        label = tk.Label(
            self.tooltip_window, 
            text=self.text, 
            justify=tk.LEFT, 
            background=self.theme.get('BG_WIDGET', '#4A4A4A'), 
            foreground=self.theme.get('TEXT_PRIMARY', '#E0E0E0'), 
            relief=tk.SOLID, 
            borderwidth=1,
            font=self.theme.get('FONT_SMALL', ('Segoe UI', 8)),
            wraplength=self.wraplength,
            padding=(5, 5)
        )
        label.pack(ipadx=1, ipady=1)

    def _hide_tooltip(self, event=None):
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None
# --- ENDE Tooltip ---


class TribeTab:
    """
    Verwaltet alle Widgets und Updates für den "Stamm"-Tab (Gruppenzustände).
    """

    def __init__(self, game, theme, plot_manager):
        self.game = game
        self.theme = theme
        self.plot_manager = plot_manager 

        # --- UI-Status ---
        self.active_status_key = 'hygiene' 
        self.active_plot_timespan_sec = const.TRIBE_PLOT_TIMESPANS['5 Min'] 

        # Mapping
        self.status_keys_map = const.TRIBE_PLOT_STATUS_KEYS
        self.plot_timespan_map = const.TRIBE_PLOT_TIMESPANS

        # --- Widget-Referenzen ---
        self.labels = {} 
        self.detail_frames = {} 
        self.description_label = None 
        self.status_combobox = None
        self.plot_buttons = {} 
        
        self.injury_breakdown_frame = None 
        self.injury_reasons_label = None # NEU: Label für Gründe
        
        # Cache für Breakdown-Liste, um Flackern zu vermeiden
        self._breakdown_widgets_cache = {} # Key: role_name, Value: (frame, label_count, label_risk)

    def create_widgets(self, parent_frame):
        """Erstellt den Inhalt des Stamm-Tabs."""
        
        # Haupt-Container
        main_paned_window = ttk.PanedWindow(parent_frame, orient=tk.HORIZONTAL)
        main_paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # --- 1. Linke Seite (Info) ---
        left_frame = ttk.Frame(main_paned_window, style="TFrame")
        main_paned_window.add(left_frame, weight=1) 

        # 1a. Dropdown-Auswahl
        dropdown_frame = ttk.Frame(left_frame, style="TFrame")
        dropdown_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(dropdown_frame, text="Statuswert:", style="Primary.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        
        dropdown_values = list(self.status_keys_map.keys())
        self.status_combobox = ttk.Combobox(
            dropdown_frame, 
            values=dropdown_values, 
            state="readonly",
            style="Tribe.TCombobox",
            font=self.theme['FONT_BOLD']
        )
        self.status_combobox.set(dropdown_values[0]) 
        self.status_combobox.pack(fill=tk.X, expand=True, side=tk.RIGHT)
        self.status_combobox.bind("<<ComboboxSelected>>", self._on_status_selected)

        # 1b. Details (Berechnung)
        details_container_frame = ttk.LabelFrame(
            left_frame, 
            text="Berechnung & Details", 
            style="Primary.TLabelframe", 
            padding=10
        )
        details_container_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self._create_all_detail_frames(details_container_frame)

        # 1c. Beschreibung (Auswirkungen)
        description_frame = ttk.LabelFrame(
            left_frame, 
            text="Auswirkungen", 
            style="Primary.TLabelframe", 
            padding=10
        )
        description_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.description_label = ttk.Label(
            description_frame, 
            text="", 
            style="Secondary.TLabel", 
            wraplength=450, 
            justify=tk.LEFT
        )
        self.description_label.pack(fill=tk.X)

        # --- 2. Rechte Seite (Plot) ---
        right_frame = ttk.Frame(main_paned_window, style="TFrame")
        main_paned_window.add(right_frame, weight=2) 

        # 2a. Plot-Kontroll-Buttons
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

        # 2b. Plot-Canvas
        plot_canvas_frame = ttk.Frame(right_frame, style="TFrame", relief=tk.SUNKEN, borderwidth=1)
        plot_canvas_frame.pack(fill=tk.BOTH, expand=True)

        if self.plot_manager:
            self.plot_manager.embed_plot(plot_canvas_frame)
        else:
            ttk.Label(plot_canvas_frame, text="Plot-Feature nicht verfügbar.", style="Warn.TLabel").pack(padx=10, pady=10)

        # --- Initialisierung ---
        self._on_status_selected(None)
        self._set_plot_timespan(self.active_plot_timespan_sec, _initial_call=True)

    def _create_all_detail_frames(self, parent_container):
        """Erstellt alle einzelnen Detail-Frames (für Hygiene, Zusammenhalt etc.)"""
        
        # --- 1. Hygiene ---
        frame_h = ttk.Frame(parent_container, style="TFrame")
        self.detail_frames['hygiene'] = frame_h
        self.labels['hygiene_abnahme'] = self._create_detail_row(frame_h, "Abnahme (Basis):")
        self.labels['hygiene_regen_mod'] = self._create_detail_row(frame_h, "Regen-Modifikator:")

        # --- 2. Sozialer Zusammenhalt ---
        frame_z = ttk.Frame(parent_container, style="TFrame")
        self.detail_frames['zusammenhalt'] = frame_z
        self.labels['zusammenhalt_aenderung'] = self._create_detail_row(frame_z, "Aktuelle Änderung:")

        # --- 3. Parasitenbefall ---
        frame_p = ttk.Frame(parent_container, style="TFrame")
        self.detail_frames['parasiten'] = frame_p
        self.labels['parasiten_aenderung'] = self._create_detail_row(frame_p, "Aktuelle Änderung:")
        self.labels['parasiten_malus'] = self._create_detail_row(frame_p, "Nahrungs-Malus:")
        
        # --- 4. Ernährung ---
        frame_e = ttk.Frame(parent_container, style="TFrame")
        self.detail_frames['ernaehrung'] = frame_e
        ttk.Label(frame_e, text="Der Wert (0-100%) wird in der Statusleiste\nund im Plot angezeigt.", style="Secondary.TLabel").pack(pady=5)

        # --- 5. Verletzungsrisiko ---
        frame_v = ttk.Frame(parent_container, style="TFrame")
        self.detail_frames['verletzung'] = frame_v
        
        # Statische Zeilen
        self.labels['verletzung_avg'] = self._create_detail_row(frame_v, "Ø Risiko (Stamm):")
        self.labels['verletzung_status_mod'] = self._create_detail_row(frame_v, "Status-Modifikator:")
        
        # Dynamisches Label für Gründe (unter Modifikator)
        self.injury_reasons_label = ttk.Label(frame_v, text="", style="Small.Secondary.TLabel", wraplength=200, justify="right")
        self.injury_reasons_label.pack(anchor="e", padx=5, pady=(0, 5))
        
        # Header für die Liste
        ttk.Separator(frame_v, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        ttk.Label(frame_v, text="Risiko nach Gruppe:", style="BoldPrimary.TLabel").pack(anchor="w", padx=5)
        
        # Dynamischer Container für die Liste
        self.injury_breakdown_frame = ttk.Frame(frame_v, style="TFrame")
        self.injury_breakdown_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # --- 6. Krankheitsrisiko ---
        frame_k = ttk.Frame(parent_container, style="TFrame")
        self.detail_frames['krankheit'] = frame_k
        self.labels['krankheit_chance'] = self._create_detail_row(frame_k, "Aktuelle Chance:")

    def update(self):
        """Aktualisiert die Detail-Labels."""
        if not self.labels or not hasattr(self.game, 'stats_manager'):
            return 
            
        stats = self.game.stats_manager.group_stats

        # --- Hygiene ---
        hygiene_abnahme_min = stats.get('hygiene_abnahme_rate_sec', 0) * 60
        self.labels['hygiene_abnahme'].config(text=f"{-hygiene_abnahme_min:.2f} % / min")
        regen_mod = stats.get('hygiene_regen_mod', 1.0)
        self.labels['hygiene_regen_mod'].config(text=f"x {regen_mod:.1f}")

        # --- Zusammenhalt ---
        zusammenhalt_aenderung_min = stats.get('zusammenhalt_aenderung_rate_sec', 0) * 60
        style = self._get_style_for_value(zusammenhalt_aenderung_min)
        self.labels['zusammenhalt_aenderung'].config(text=f"{zusammenhalt_aenderung_min:+.2f} % / min", style=style)

        # --- Parasiten ---
        parasiten_aenderung_min = stats.get('parasiten_aenderung_rate_sec', 0) * 60
        style = self._get_style_for_value(parasiten_aenderung_min, invert_color=True)
        self.labels['parasiten_aenderung'].config(text=f"{parasiten_aenderung_min:+.2f} % / min", style=style)
        
        parasiten_malus_faktor = 1.0 + ((const.PARASITEN_NAHRUNGS_MALUS - 1.0) * (self.game.parasiten_befall_percent / 100.0))
        style = self._get_style_for_value(parasiten_malus_faktor, base_value=1.0, invert_color=True)
        self.labels['parasiten_malus'].config(text=f"x {parasiten_malus_faktor:.2f}", style=style)

        # --- Verletzung ---
        if self.active_status_key == 'verletzung':
            # 1. Standardwerte
            risk_avg = stats.get('verletzung_risk_avg_percent', 0.0)
            style_avg = self._get_style_for_value(risk_avg, base_value=0.001, invert_color=True)
            self.labels['verletzung_avg'].config(text=f"{risk_avg:.3f} % / min", style=style_avg)
            
            risk_status_mod = stats.get('verletzung_risk_status_mod', 1.0)
            style_mod = self._get_style_for_value(risk_status_mod, base_value=1.0, invert_color=True)
            self.labels['verletzung_status_mod'].config(text=f"x {risk_status_mod:.1f}", style=style_mod)

            # 2. Gründe für Modifikator anzeigen (NEU)
            mod_reasons = stats.get('verletzung_risk_mod_reasons', [])
            if mod_reasons:
                self.injury_reasons_label.config(text="\n".join(mod_reasons))
            else:
                self.injury_reasons_label.config(text="")

            # 3. Dynamische Liste aktualisieren (Optimiert gegen Flackern)
            if self.injury_breakdown_frame:
                breakdown_data = stats.get('verletzung_risk_breakdown', [])
                # Sortieren: Höchstes Risiko zuerst
                breakdown_data.sort(key=lambda x: x['risk'], reverse=True)
                
                # Set von aktiven Rollen in diesem Tick
                current_role_keys = set()
                
                for entry in breakdown_data:
                    role_key = entry['role']
                    current_role_keys.add(role_key)
                    
                    display_name = ROLE_DISPLAY_NAMES.get(role_key, role_key.capitalize())
                    count = entry['count']
                    risk = entry['risk']
                    
                    # Style basierend auf Risiko
                    style_risk = "Small.BoldGood.TLabel"
                    if risk > 0.2: style_risk = "Small.BoldWarn.TLabel"
                    if risk > 0.5: style_risk = "Small.BoldBad.TLabel"
                    
                    # Prüfen, ob Widget schon existiert
                    if role_key in self._breakdown_widgets_cache:
                        # Update existierender Widgets
                        frame, label_count, label_risk = self._breakdown_widgets_cache[role_key]
                        
                        # Text aktualisieren, wenn nötig (vermeidet unnötige config calls)
                        new_text_count = f"{display_name} ({count})"
                        if label_count.cget("text") != new_text_count:
                            label_count.config(text=new_text_count)
                            
                        new_text_risk = f"{risk:.2f}%"
                        if label_risk.cget("text") != new_text_risk:
                            label_risk.config(text=new_text_risk)
                            
                        # Style aktualisieren
                        if label_risk.cget("style") != style_risk:
                            label_risk.config(style=style_risk)
                            
                        # Sicherstellen, dass es sichtbar ist (falls vorher entfernt)
                        if not frame.winfo_viewable():
                             frame.pack(fill=tk.X, pady=1)
                             
                        # Umpacken ans Ende (für Sortierung) ist schwierig ohne komplettes Neuzeichnen.
                        # Wir akzeptieren hier eine leichte Unordnung bei dynamischen Änderungen ODER 
                        # nutzen pack_forget() + pack() was flackern KANN.
                        # Besser: Wir packen in der Reihenfolge der sortierten Liste neu, wenn sich die Position ändert.
                        # Einfachste Lösung gegen Flackern: Nur Werte updaten. Sortierung ist meist stabil.
                        frame.pack(fill=tk.X, pady=1) # Re-Pack für Reihenfolge

                    else:
                        # Neu erstellen
                        row_frame = ttk.Frame(self.injury_breakdown_frame, style="TFrame")
                        row_frame.pack(fill=tk.X, pady=1)
                        
                        lbl_count = ttk.Label(row_frame, text=f"{display_name} ({count})", 
                                  style="Small.Primary.TLabel", anchor="w")
                        lbl_count.pack(side=tk.LEFT, padx=(10, 0))
                        
                        lbl_risk = ttk.Label(row_frame, text=f"{risk:.2f}%", 
                                  style=style_risk, anchor="e")
                        lbl_risk.pack(side=tk.RIGHT, padx=5)
                        
                        self._breakdown_widgets_cache[role_key] = (row_frame, lbl_count, lbl_risk)

                # Entfernen von Widgets, die nicht mehr in den Daten sind
                to_remove = []
                for role_key, widgets in self._breakdown_widgets_cache.items():
                    if role_key not in current_role_keys:
                        widgets[0].destroy() # Frame zerstören
                        to_remove.append(role_key)
                
                for k in to_remove:
                    del self._breakdown_widgets_cache[k]

        # --- Krankheit ---
        krankheit_chance_min = stats.get('krankheit_chance_pro_sec', 0) * 60
        style = self._get_style_for_value(krankheit_chance_min, invert_color=True)
        self.labels['krankheit_chance'].config(text=f"{krankheit_chance_min:.3f} % / min", style=style)

    def trigger_plot_update(self, plot_times_min, plot_values, status_key, timespan_sec, current_game_time_sec):
        """Wird vom UIManager (via StatsManager) aufgerufen."""
        if self.plot_manager:
            # Spezielle Behandlung für Verletzungsrisiko: Kleines Y-Limit, da Werte sehr niedrig sind?
            # Wir lassen es erstmal 0-100 für Konsistenz, aber für kleine Werte sieht man wenig.
            # Besser: Auto-Scale für Verletzung zulassen.
            
            force_y_100 = True
            if status_key == 'verletzung':
                force_y_100 = False # Erlaubt Zoom auf kleine Werte
            
            y_max = 100.0
            if not force_y_100:
                y_max = max(max(plot_values) * 1.2, 1.0) if plot_values else 1.0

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
        selected_text = self.status_combobox.get()
        new_key = self.status_keys_map.get(selected_text)
        
        if not new_key:
            return
            
        if event is None or new_key != self.active_status_key:
            self.active_status_key = new_key

            # 1. Detail-Fenster wechseln
            for key, frame in self.detail_frames.items():
                if key == new_key:
                    frame.pack(fill=tk.BOTH, expand=True)
                else:
                    frame.pack_forget()

            # 2. Beschreibungstext aktualisieren
            try:
                info_text = const.TRIBE_TAB_INFO_TEXTS[new_key]
                self.description_label.config(text=info_text)
            except KeyError:
                self.description_label.config(text=f"Info-Text für '{new_key}' nicht gefunden.")

            # 3. Plot-Update auslösen
            self.game.stats_manager.trigger_tribe_plot_update()
            
            # 4. Sofortiges Update erzwingen
            self.update()


    def _set_plot_timespan(self, timespan_sec, _initial_call=False):
        self.active_plot_timespan_sec = timespan_sec
        
        for ts, btn in self.plot_buttons.items():
            if ts == timespan_sec:
                btn.config(style="Active.Bilanz.TButton")
            else:
                btn.config(style="Bilanz.TButton")

        if not _initial_call:
            self.game.stats_manager.trigger_tribe_plot_update()


    # --- Helfermethoden ---

    def _create_detail_row(self, parent, text):
        row_frame = ttk.Frame(parent, style="TFrame")
        row_frame.pack(fill=tk.X, pady=1)
        
        label_text = ttk.Label(row_frame, text=text, style="Primary.TLabel", anchor="w")
        label_text.pack(side=tk.LEFT, padx=(5, 10))
            
        label_value = ttk.Label(row_frame, text="0.0", style="BoldPrimary.TLabel", anchor="e")
        label_value.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=5)
        
        return label_value

    def _get_style_for_value(self, value, base_value=0.0, invert_color=False):
        base_style = "BoldPrimary.TLabel"
        style_good = "BoldGood.TLabel"
        style_bad = "BoldWarn.TLabel"
        
        if invert_color:
            style_good, style_bad = style_bad, style_good

        if value > (base_value + 0.001):
            return style_good
        elif value < (base_value - 0.001):
            return style_bad
        else:
            return base_style
