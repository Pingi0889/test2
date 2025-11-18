# DATEI: ui_research_tab.py
import tkinter as tk
from tkinter import ttk
from research_manager import ResearchManager
import constants as c

class ResearchTab:
    """
    Verwaltet die grafische Darstellung des Technologiebaums auf einem Canvas.
    Ersetzt die Listen-Ansicht durch eine Karten-Ansicht.
    """
    
    def __init__(self, game, handlers, theme):
        self.game = game
        self.handlers = handlers
        self.theme = theme
        
        self.selected_research_id = None
        
        # Mapping von Canvas-Tags zu Research-IDs für Klick-Events
        self.tag_map = {} 
        
        # GUI Widgets
        self.paned_window = None
        self.canvas = None
        self.details_frame = None
        
        # Details Widgets
        self.details_title = None
        self.details_desc = None
        self.details_cost_label = None
        self.details_duration_label = None
        self.details_workers_label = None
        self.details_prereq_label = None
        self.start_button = None

    def create_widgets(self, parent_frame):
        """Erstellt den Inhalt des Forschung-Tabs (Canvas + Details)."""
        
        # Haupt-Layout: SplitPane (Oben/Unten oder Links/Rechts - hier Oben Baum, Unten Details)
        self.paned_window = ttk.PanedWindow(parent_frame, orient=tk.VERTICAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 1. Canvas Frame (Der Baum)
        canvas_frame = ttk.Frame(self.paned_window, relief=tk.SUNKEN)
        self.paned_window.add(canvas_frame, weight=3) # Mehr Platz für den Baum

        # Scrollbars für Canvas (falls der Baum groß wird)
        h_scroll = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
        v_scroll = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
        
        self.canvas = tk.Canvas(
            canvas_frame,
            bg=self.theme['BG_WIDGET'],
            highlightthickness=0,
            xscrollcommand=h_scroll.set,
            yscrollcommand=v_scroll.set
        )
        
        h_scroll.config(command=self.canvas.xview)
        v_scroll.config(command=self.canvas.yview)
        
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 2. Detail Frame (Unten)
        self.details_frame = ttk.Frame(self.paned_window, padding=10)
        self.paned_window.add(self.details_frame, weight=1)

        # Layout im Detail Frame (Links Infos, Rechts Button)
        info_container = ttk.Frame(self.details_frame)
        info_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        button_container = ttk.Frame(self.details_frame)
        button_container.pack(side=tk.RIGHT, fill=tk.Y, padx=20)

        self.details_title = ttk.Label(info_container, text="Forschung", font=self.theme['FONT_HEADER'])
        self.details_title.pack(anchor="w")
        
        self.details_desc = ttk.Label(
            info_container, 
            text="Wähle eine Technologie aus dem Baum.", 
            wraplength=600, 
            justify=tk.LEFT,
            font=self.theme['FONT_NORMAL']
        )
        self.details_desc.pack(anchor="w", pady=5)
        
        # Grid für Metadaten
        meta_frame = ttk.Frame(info_container)
        meta_frame.pack(anchor="w", pady=5)
        
        self.details_cost_label = ttk.Label(meta_frame, text="Kosten: -")
        self.details_cost_label.grid(row=0, column=0, sticky="w", padx=(0, 15))
        
        self.details_duration_label = ttk.Label(meta_frame, text="Dauer: -")
        self.details_duration_label.grid(row=0, column=1, sticky="w", padx=(0, 15))
        
        self.details_workers_label = ttk.Label(meta_frame, text="Forscher: -")
        self.details_workers_label.grid(row=1, column=0, sticky="w", padx=(0, 15))
        
        self.details_prereq_label = ttk.Label(meta_frame, text="Benötigt: -")
        self.details_prereq_label.grid(row=1, column=1, sticky="w", padx=(0, 15))

        # Start Button (Groß)
        self.start_button = tk.Button(
            button_container, 
            text="Forschung starten", 
            command=self._on_start_button_click, 
            state="disabled",
            font=self.theme['FONT_BOLD'], 
            fg=self.theme['BTN_FG'], 
            bg=self.theme['BTN_BG'],
            activebackground=self.theme['BTN_ACTIVE'], 
            relief=tk.RAISED, 
            bd=3, 
            padx=20,
            pady=10
        )
        self.start_button.pack(pady=10)

        # Initial zeichnen
        self.update()

    def update(self):
        """Aktualisiert den Tech-Tree Canvas und die Details."""
        self._draw_tech_tree()
        self.refresh_details()

    def _draw_tech_tree(self):
        """Zeichnet Nodes und Verbindungen basierend auf research_data."""
        self.canvas.delete("all")
        self.tag_map = {}
        
        # Alle Forschungen holen
        all_research = self.game.research_manager.research_data
        
        # 1. Sichtbare Nodes filtern und Koordinaten berechnen
        visible_nodes = {}
        for rid, data in all_research.items():
            if data['status'] != ResearchManager.LOCKED:
                col, row = data.get('coords', (0, 0))
                
                # Berechne Pixel-Koordinaten
                # Offset + (Index * (Breite + Gap))
                x = c.RESEARCH_OFFSET_X + col * (c.RESEARCH_NODE_WIDTH + c.RESEARCH_GRID_X)
                y = c.RESEARCH_OFFSET_Y + row * (c.RESEARCH_NODE_HEIGHT + c.RESEARCH_GRID_Y)
                
                visible_nodes[rid] = {
                    'x': x, 
                    'y': y, 
                    'data': data,
                    'center_x': x + c.RESEARCH_NODE_WIDTH // 2,
                    'center_y': y + c.RESEARCH_NODE_HEIGHT // 2,
                    'right_x': x + c.RESEARCH_NODE_WIDTH,
                    'left_x': x,
                    'mid_y': y + c.RESEARCH_NODE_HEIGHT // 2
                }

        # 2. Verbindungen zeichnen (Zuerst, damit sie "hinter" den Nodes sind)
        for rid, node_info in visible_nodes.items():
            prereqs = node_info['data']['prerequisites']
            for pid in prereqs:
                # Nur zeichnen, wenn Parent AUCH sichtbar ist (sollte immer so sein)
                if pid in visible_nodes:
                    parent = visible_nodes[pid]
                    self._draw_curved_connection(
                        parent['right_x'], parent['mid_y'],
                        node_info['left_x'], node_info['mid_y']
                    )

        # 3. Nodes zeichnen
        for rid, node_info in visible_nodes.items():
            self._draw_node(rid, node_info)
            
        # Canvas Scrollregion anpassen
        self.canvas.config(scrollregion=self.canvas.bbox("all"))

    def _draw_curved_connection(self, x1, y1, x2, y2):
        """Zeichnet eine weiche Bezier-Kurve zwischen zwei Punkten."""
        # Kontrollpunkte für S-Kurve: Horizontal auslaufend
        dist = (x2 - x1) / 2
        ctrl1_x = x1 + dist
        ctrl1_y = y1
        ctrl2_x = x2 - dist
        ctrl2_y = y2
        
        self.canvas.create_line(
            x1, y1, ctrl1_x, ctrl1_y, ctrl2_x, ctrl2_y, x2, y2,
            smooth=True,
            width=c.RESEARCH_LINE_WIDTH,
            fill=c.RESEARCH_LINE_COLOR,
            arrow=tk.LAST,  # Pfeil am Ende
            arrowshape=(10, 12, 5)
        )

    def _draw_node(self, rid, info):
        """Zeichnet einen einzelnen Technologie-Knoten."""
        x, y = info['x'], info['y']
        w, h = c.RESEARCH_NODE_WIDTH, c.RESEARCH_NODE_HEIGHT
        data = info['data']
        status = data['status']
        
        # Farbwahl basierend auf Status
        bg_color = self.theme['RESEARCH_UNLOCKED'] # Grau default
        border_color = self.theme['RESEARCH_BORDER_UNLOCKED'] # Orange default
        text_color = "#FFFFFF"
        
        if status == ResearchManager.COMPLETING:
            bg_color = self.theme['RESEARCH_ACTIVE']
            border_color = self.theme['RESEARCH_BORDER_ACTIVE']
        elif status == ResearchManager.COMPLETED:
            bg_color = self.theme['RESEARCH_COMPLETED']
            border_color = self.theme['RESEARCH_BORDER_COMPLETED']
            
        # Auswahl-Highlight
        width = 2
        if rid == self.selected_research_id:
            border_color = self.theme['RESEARCH_SELECTED']
            width = 3
            
        # Rechteck (Node)
        rect_tag = f"node_{rid}"
        self.canvas.create_rectangle(
            x, y, x+w, y+h,
            fill=bg_color,
            outline=border_color,
            width=width,
            tags=(rect_tag, "node")
        )
        
        # Text (Name)
        text_tag = f"text_{rid}"
        self.canvas.create_text(
            x + w/2, y + h/2,
            text=data['name'],
            width=w-10, # Word wrap
            justify=tk.CENTER,
            fill=text_color,
            font=self.theme['FONT_BOLD'],
            tags=(text_tag, "node")
        )
        
        # Event Binding für Klick
        self.tag_map[rect_tag] = rid
        self.tag_map[text_tag] = rid
        
        self.canvas.tag_bind(rect_tag, "<Button-1>", lambda e, r=rid: self._on_node_click(r))
        self.canvas.tag_bind(text_tag, "<Button-1>", lambda e, r=rid: self._on_node_click(r))

    def _on_node_click(self, research_id):
        """Callback wenn ein Node geklickt wird."""
        self.selected_research_id = research_id
        self.update() # Neu zeichnen für Selektions-Rahmen

    def refresh_details(self):
        """Aktualisiert den unteren Bereich."""
        if not self.selected_research_id:
            self.details_title.config(text="Keine Auswahl")
            self.details_desc.config(text="Bitte wählen Sie eine Technologie aus dem Baum.")
            self.start_button.config(state="disabled", text="---")
            return
            
        details = self.game.research_manager.get_research_details(self.selected_research_id)
        if not details:
            return

        # Texte
        self.details_title.config(text=details['name'])
        self.details_desc.config(text=details['description'])
        
        cost_str = self.game.formatiere_kosten(details['cost']).replace("Kosten: ", "")
        self.details_cost_label.config(text=f"Kosten: {cost_str}")
        self.details_duration_label.config(text=f"Dauer: {details['duration_sec']}s")
        self.details_workers_label.config(text=f"Forscher: {details['worker_cost']}")
        
        prereq_str = "Keine"
        if details['prerequisites']:
            prereq_names = [self.game.research_manager.get_research_details(pid)['name'] for pid in details['prerequisites']]
            prereq_str = ", ".join(prereq_names)
        self.details_prereq_label.config(text=f"Benötigt: {prereq_str}")
        
        # Button Logik
        button_state = "disabled"
        button_text = "Forschung starten"
        
        if details['status'] == ResearchManager.UNLOCKED:
            if self.game.current_research_project is not None:
                button_text = "Andere Forschung läuft"
            elif not self.game.research_manager.check_prerequisites(self.selected_research_id):
                button_text = "Voraussetzung fehlt"
            elif not self.game.kann_kaufen(details['cost']):
                button_text = "Zu wenig Ressourcen"
            elif details['worker_cost'] > self.game.unassigned_forscher:
                button_text = f"Zu wenig Forscher ({self.game.unassigned_forscher}/{details['worker_cost']})"
            else:
                button_state = "normal"
        elif details['status'] == ResearchManager.COMPLETING:
            button_text = "Wird erforscht..."
        elif details['status'] == ResearchManager.COMPLETED:
            button_text = "Erforscht"
            
        self.start_button.config(state=button_state, text=button_text)

    def _on_start_button_click(self):
        if self.selected_research_id:
            self.handlers['research'].on_start_research(self.selected_research_id)
            self.update()
