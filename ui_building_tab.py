# ui_building_tab.py
import tkinter as tk
from tkinter import ttk
import os

# Import für Gebäude-Bilder (Pillow)
try:
    from PIL import Image, ImageTk
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False
    print("WARNUNG: Pillow (PIL) nicht gefunden. Gebäude-Bilder werden deaktiviert.")

class BuildingTab:
    """
    Verwaltet die Erstellung und Aktualisierung aller Widgets 
    im "Lager"-Tab (Tab 2).
    """

    def __init__(self, game, handlers, theme):
        self.game = game
        self.handlers = handlers
        self.theme = theme
        self.pillow_available = PILLOW_AVAILABLE
        
        # GUI-Variablen (Gebäude-Tab)
        self.building_widgets = {} # Speichert Widgets pro Gebäude-ID
        self.building_images = {} # Um Bildreferenzen zu halten (wichtig für Tkinter!)

    def create_widgets(self, tab_frame):
        """Erstellt den Inhalt des 'Lager'-Tabs mit einem scrollbaren Bereich."""
        theme = self.theme
        
        # Container für Canvas und Scrollbar
        container = tk.Frame(tab_frame, bg=theme['BG_PRIMARY'])
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        canvas = tk.Canvas(container, bg=theme['BG_PRIMARY'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview, style='Vertical.TScrollbar')
        
        # WICHTIG: Das scrollbare Frame, das alle Gebäude-Widgets enthalten wird
        scrollable_frame = tk.Frame(canvas, bg=theme['BG_PRIMARY'])
        
        # Verknüpft das Frame mit dem Canvas
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack-Reihenfolge ist wichtig
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        # Diese Funktion sorgt dafür, dass das Scrollen funktioniert, wenn sich die Fenstergröße ändert
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            
        scrollable_frame.bind("<Configure>", on_frame_configure)
        
        # Bindet das Mausrad (plattformübergreifend)
        def _on_mousewheel(event):
            # Windows/macOS
            if event.num == 4 or event.delta > 0:
                canvas.yview_scroll(-1, "units")
            # Windows/macOS
            elif event.num == 5 or event.delta < 0:
                canvas.yview_scroll(1, "units")
                
        # Unix/Linux (Up)
        canvas.bind_all("<Button-4>", _on_mousewheel, add=True)
        # Unix/Linux (Down)
        canvas.bind_all("<Button-5>", _on_mousewheel, add=True)
        # Windows/macOS
        canvas.bind_all("<MouseWheel>", _on_mousewheel, add=True)

        # Erstellt die eigentlichen Gebäude-Widgets in diesem scrollbaren Frame
        self._create_building_widgets(scrollable_frame)

    def _create_building_widgets(self, parent_frame):
        """Erstellt die Widgets für jedes Gebäude und speichert sie."""
        theme = self.theme
        all_ids = self.game.building_manager.get_all_building_ids()
        
        # Pfad zu den Bildern definieren
        try:
            # Pfad zur ui_building_tab.py Datei
            script_path = os.path.dirname(os.path.abspath(__file__)) 
        except NameError:
            # Fallback für Umgebungen, in denen __file__ nicht definiert ist
            script_path = os.getcwd() 
            
        image_path_base = os.path.join(script_path, "assets", "images")
        
        # Fallback-Bild, falls Pillow fehlt oder Bild nicht lädt
        fallback_image = None
        if self.pillow_available:
            try:
                # Erstelle ein einfaches graues 64x64 Fallback-Bild
                fallback_pil_img = Image.new('RGBA', (64, 64), (80, 80, 80, 255))
                fallback_image = ImageTk.PhotoImage(fallback_pil_img)
                self.building_images['_fallback'] = fallback_image # Referenz speichern
            except Exception as e:
                print(f"Konnte Fallback-Bild nicht erstellen: {e}")
                fallback_image = None 

        for building_id in all_ids:
            data = self.game.building_manager.get_building_data(building_id)
            if not data:
                continue

            # "Karten"-Frame für jedes Gebäude
            card = tk.Frame(parent_frame, bg=theme['BG_SECONDARY'], bd=2, relief=tk.RIDGE, padx=10, pady=10)
            card.pack(fill=tk.X, expand=True, pady=(0, 10))
            
            # Bild-Label (links)
            image_label = None
            if self.pillow_available:
                image_label = tk.Label(card, bg=theme['BG_SECONDARY'])
                img_ref = fallback_image # Standard-Fallback
                
                image_file = data.get('image_file')
                if image_file:
                    try:
                        img_path = os.path.join(image_path_base, image_file)
                        if os.path.exists(img_path):
                            pil_img = Image.open(img_path)
                            pil_img = pil_img.resize((64, 64), Image.LANCZOS) # Skalieren
                            img_tk = ImageTk.PhotoImage(pil_img)
                            self.building_images[building_id] = img_tk # WICHTIG: Referenz speichern
                            img_ref = img_tk
                        else:
                            print(f"Bild nicht gefunden: {img_path}")
                    except Exception as e:
                        print(f"Fehler beim Laden des Bildes {image_file}: {e}")
                        
                if img_ref:
                    image_label.config(image=img_ref)
                
                image_label.pack(side=tk.LEFT, padx=(0, 10), anchor="nw")

            # Content-Frame (rechts)
            content_frame = tk.Frame(card, bg=theme['BG_SECONDARY'])
            content_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

            # --- Titel und Beschreibung (im content_frame) ---
            name_label = tk.Label(content_frame, text=f"{data['name']} (Level {data['level']})", 
                                  font=theme['FONT_HEADER'], fg=theme['TEXT_HEADER'], bg=theme['BG_SECONDARY'])
            name_label.pack(anchor="w")
            
            desc_label = tk.Label(content_frame, text=data['description'], 
                                  font=theme['FONT_SMALL'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY'],
                                  wraplength=620, justify=tk.LEFT) # Wraplength angepasst
            desc_label.pack(anchor="w", pady=(5, 10))

            # --- Boni und Risiken (im content_frame) ---
            bonus_label = tk.Label(content_frame, text=f"Bonus: {data['bonuses']}", 
                                   font=theme['FONT_NORMAL'], fg='#4CAF50', bg=theme['BG_SECONDARY'], justify=tk.LEFT)
            bonus_label.pack(anchor="w")
            
            risk_label = tk.Label(content_frame, text=f"Risiko: {data['risks']}", 
                                  font=theme['FONT_NORMAL'], fg='#FF5722', bg=theme['BG_SECONDARY'], justify=tk.LEFT)
            risk_label.pack(anchor="w")
            
            upkeep_label = tk.Label(content_frame, text=f"Unterhalt: {data['upkeep']}", 
                                    font=theme['FONT_NORMAL'], fg=theme['TEXT_SECONDARY'], bg=theme['BG_SECONDARY'], justify=tk.LEFT)
            upkeep_label.pack(anchor="w", pady=(0, 10))

            ttk.Separator(content_frame, orient='horizontal').pack(fill='x', pady=5)
            
            # --- Interaktions-Frame (im content_frame) ---
            action_frame = tk.Frame(content_frame, bg=theme['BG_SECONDARY'])
            action_frame.pack(fill=tk.X, expand=True)

            # Arbeiter-Zuweisung
            worker_frame = tk.Frame(action_frame, bg=theme['BG_SECONDARY'])
            worker_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            worker_label = tk.Label(worker_frame, text=f"Arbeiter: {data['workers_assigned']}/{data['workers_max']}", 
                                    font=theme['FONT_BOLD'], fg=theme['TEXT_PRIMARY'], bg=theme['BG_SECONDARY'])
            worker_label.pack(side=tk.LEFT, padx=(0, 10))

            assign_button = tk.Button(worker_frame, text="+", 
                                      command=lambda b=building_id: self.handlers['building'].on_assign_worker(b),
                                      font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                      activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, width=3)
            assign_button.pack(side=tk.LEFT, padx=5)
            
            remove_button = tk.Button(worker_frame, text="-", 
                                      command=lambda b=building_id: self.handlers['building'].on_remove_worker(b),
                                      font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                      activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, width=3)
            remove_button.pack(side=tk.LEFT)

            # Upgrade-Button
            upgrade_frame = tk.Frame(action_frame, bg=theme['BG_SECONDARY'])
            upgrade_frame.pack(side=tk.RIGHT)
            
            upgrade_label = tk.Label(upgrade_frame, text=f"Upgrade: {data['upgrade_description']} (Kosten: ...)", 
                                     font=theme['FONT_SMALL'], fg=theme['TEXT_SECONDARY'], bg=theme['BG_SECONDARY'])
            upgrade_label.pack(anchor="e")
            
            upgrade_button = tk.Button(upgrade_frame, text="Erweitern", 
                                       command=lambda b=building_id: self.handlers['building'].on_upgrade_building(b),
                                       font=theme['FONT_BOLD'], fg=theme['BTN_FG'], bg=theme['BTN_BG'],
                                       activebackground=theme['BTN_ACTIVE'], relief=tk.RAISED, bd=2, padx=5)
            upgrade_button.pack(anchor="e", pady=(5,0))

            # Speichert alle Widgets, die aktualisiert werden müssen
            self.building_widgets[building_id] = {
                'name_label': name_label,
                'worker_label': worker_label,
                'assign_button': assign_button,
                'remove_button': remove_button,
                'upgrade_label': upgrade_label,
                'upgrade_button': upgrade_button,
                'image_label': image_label
            }
            
    def update(self):
        """Aktualisiert alle Widgets im Gebäude-Tab."""
        if not self.building_widgets: # Nicht aktualisieren, wenn noch nicht erstellt
            return
            
        theme = self.theme
        game = self.game
        
        for building_id, widgets in self.building_widgets.items():
            data = self.game.building_manager.get_building_data(building_id)
            if not data:
                continue

            # Aktualisiert Texte
            widgets['name_label'].config(text=f"{data['name']} (Level {data['level']})")
            widgets['worker_label'].config(text=f"Arbeiter: {data['workers_assigned']}/{data['workers_max']}")
            
            upgrade_cost_str = game.formatiere_kosten(data['upgrade_cost'])
            widgets['upgrade_label'].config(text=f"Upgrade: {data['upgrade_description']} ({upgrade_cost_str})")

            # --- Aktualisiert Button-Status ---
            
            # Upgrade-Button
            can_buy = game.kann_kaufen(data['upgrade_cost'])
            if can_buy:
                widgets['upgrade_button'].config(state=tk.NORMAL, bg=theme['BTN_BG'], fg=theme['BTN_FG'])
            else:
                widgets['upgrade_button'].config(state=tk.DISABLED, bg=theme['BTN_DISABLED_BG'], fg=theme['BTN_DISABLED_FG'])
                
            # Zuweisen-Button
            can_assign = (game.stammesmitglieder_frei > 0) and (data['workers_assigned'] < data['workers_max'])
            if can_assign:
                widgets['assign_button'].config(state=tk.NORMAL, bg=theme['BTN_BG'], fg=theme['BTN_FG'])
            else:
                widgets['assign_button'].config(state=tk.DISABLED, bg=theme['BTN_DISABLED_BG'], fg=theme['BTN_DISABLED_FG'])

            # Entfernen-Button
            can_remove = (data['workers_assigned'] > 0)
            if can_remove:
                widgets['remove_button'].config(state=tk.NORMAL, bg=theme['BTN_BG'], fg=theme['BTN_FG'])
            else:
                widgets['remove_button'].config(state=tk.DISABLED, bg=theme['BTN_DISABLED_BG'], fg=theme['BTN_DISABLED_FG'])
