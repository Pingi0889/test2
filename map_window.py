# DATEI: map_window.py
# GEÄNDERTE DATEI: map_window.py
import tkinter as tk
from map_manager import MapManager 

class MapWindow:
    
    TILE_SIZE = 15 

    # Farb-Definitionen
    COLORS = {
        MapManager.WIESE: "#a1c349",
        MapManager.WALD: "#228B22",
        MapManager.LAGER: "#D2B48C",
        MapManager.STEINBRUCH: "#8D8D8D",
        "outline": "#333333",
        # --- NEU ---
        "highlight_border": "#00FFFF", # Cyan
        "highlight_text": "#FFFFFF",   # Weiß
        # --- ENDE NEU ---
    }

    # Signatur bleibt gleich, aber der übergebene Callback in main.py wird anders sein
    def __init__(self, root, map_manager, on_close_callback, on_tile_select_callback, on_tile_hover_callback, on_tile_right_click_callback): 
        self.manager = map_manager
        self.on_close = on_close_callback 
        self.on_tile_select = on_tile_select_callback 
        self.on_tile_hover = on_tile_hover_callback 
        self.on_tile_right_click = on_tile_right_click_callback 

        self.window = tk.Toplevel(root)
        self.window.title("Weltkarte")
        self.window.resizable(False, False)

        canvas_width = self.manager.width * self.TILE_SIZE
        canvas_height = self.manager.height * self.TILE_SIZE
        
        self.canvas = tk.Canvas(self.window, 
                                width=canvas_width, 
                                height=canvas_height, 
                                bg="#70c4ff") 
        self.canvas.pack()

        self.window.protocol("WM_DELETE_WINDOW", self._handle_close)
        
        self.canvas.bind("<Button-1>", self._handle_canvas_click) 
        self.canvas.bind("<Button-3>", self._handle_canvas_right_click) 
        self.canvas.bind("<Motion>", self._on_mouse_move)   
        self.canvas.bind("<Leave>", self._on_mouse_leave)   
        
        self.tooltip_window = tk.Toplevel(self.window)
        self.tooltip_window.wm_overrideredirect(True) 
        self.tooltip_window.wm_withdraw() 
        
        self.tooltip_label = tk.Label(self.tooltip_window, 
                                       text="", 
                                       bg="lightyellow", 
                                       relief="solid", 
                                       borderwidth=1, 
                                       font=("Helvetica", 9),
                                       justify=tk.LEFT, 
                                       padx=5, pady=5)
        self.tooltip_label.pack()
        
        self.last_hovered_tile = None 

        self.draw_map()

    def draw_map(self):
        # ... (Diese Methode bleibt unverändert) ...
        self.canvas.delete("all") 
        
        for y in range(self.manager.height):
            for x in range(self.manager.width):
                
                tile_type = self.manager.get_tile(x, y)
                color = self.COLORS.get(tile_type, "red") 
                
                x1 = x * self.TILE_SIZE
                y1 = y * self.TILE_SIZE
                x2 = x1 + self.TILE_SIZE
                y2 = y1 + self.TILE_SIZE
                
                self.canvas.create_rectangle(x1, y1, x2, y2, 
                                             fill=color, 
                                             outline=self.COLORS["outline"], 
                                             width=1,
                                             tags="tile") 

    def draw_units(self, worker_groups):
        # ... (Diese Methode bleibt unverändert) ...
        self.canvas.delete("unit")
        
        unit_radius = 4 
        
        for group in worker_groups:
            x, y = group.pos_pixel
            
            x1 = x - unit_radius
            y1 = y - unit_radius
            x2 = x + unit_radius
            y2 = y + unit_radius
            
            self.canvas.create_oval(x1, y1, x2, y2, 
                                      fill=group.color, 
                                      outline="black", 
                                      width=1, 
                                      tags="unit")
    
    # --- NEUE METHODE ---
    def draw_highlights_and_text(self, assignment_data):
        """
        Zeichnet Umrandungen und Arbeiterzahlen für zugewiesene Kacheln.
        Wird im ui_update_loop aufgerufen.
        @param assignment_data: Dict {(x, y): count}
        """
        self.canvas.delete("highlight") # Alte Highlights löschen
        
        if not assignment_data:
            return
            
        for (x, y), count in assignment_data.items():
            if count == 0:
                continue
                
            x1 = x * self.TILE_SIZE
            y1 = y * self.TILE_SIZE
            x2 = x1 + self.TILE_SIZE
            y2 = y1 + self.TILE_SIZE
            
            # 1. Umrandung zeichnen
            self.canvas.create_rectangle(
                x1 + 1, y1 + 1, x2 - 1, y2 - 1, # +1/-1 für leichten inneren Rand
                outline=self.COLORS["highlight_border"], 
                width=2,
                fill="", # Transparent
                tags="highlight"
            )
            
            # 2. Text (Anzahl) zeichnen
            self.canvas.create_text(
                x1 + (self.TILE_SIZE / 2),
                y1 + (self.TILE_SIZE / 2),
                text=str(count),
                fill=self.COLORS["highlight_text"],
                font=("Helvetica", 8, "bold"),
                tags="highlight"
            )
    # --- ENDE NEU ---
    
    def _handle_canvas_click(self, event):
        # ... (Diese Methode bleibt unverändert) ...
        grid_x = event.x // self.TILE_SIZE
        grid_y = event.y // self.TILE_SIZE
        
        if self.on_tile_select:
            self.on_tile_select(grid_x, grid_y)
            
    def _handle_canvas_right_click(self, event):
        """Wird aufgerufen, wenn der Benutzer auf das Canvas klickt (Rechts)."""
        grid_x = event.x // self.TILE_SIZE
        grid_y = event.y // self.TILE_SIZE
        
        if self.on_tile_select:
            self.on_tile_select(None, None) 
        
        if self.on_tile_right_click:
            # --- GEÄNDERT: Übergibt das volle event-Objekt ---
            self.on_tile_right_click(grid_x, grid_y, event) 
    
    # --- Tooltip-Methoden (bleiben unverändert) ---
    
    def _on_mouse_move(self, event):
        # ... (Diese Methode bleibt unverändert) ...
        grid_x = event.x // self.TILE_SIZE
        grid_y = event.y // self.TILE_SIZE
        new_tile = (grid_x, grid_y)

        self.tooltip_window.wm_geometry(f"+{event.x_root + 15}+{event.y_root + 10}")

        if new_tile == self.last_hovered_tile:
            return 

        self.last_hovered_tile = new_tile
        
        if not self.tooltip_window.winfo_viewable():
            self.tooltip_window.wm_deiconify()

        self.refresh_tooltip_data() 
        
    def _on_mouse_leave(self, event):
        # ... (Diese Methode bleibt unverändert) ...
        self.tooltip_window.wm_withdraw() 
        self.last_hovered_tile = None 
    
    def refresh_tooltip_data(self):
        # ... (Diese Methode bleibt unverändert) ...
        if self.last_hovered_tile is None or not self.on_tile_hover:
            return
        
        x, y = self.last_hovered_tile
        info_text = self.on_tile_hover(x, y)
        
        if info_text:
            self.tooltip_label.config(text=info_text)
        else:
            self._on_mouse_leave(None)
    
    # -----------------------------------

    def _handle_close(self):
        # ... (Diese Methode bleibt unverändert) ...
        self.on_close()
        self.tooltip_window.destroy() 
        self.window.destroy()
