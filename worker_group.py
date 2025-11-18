# DATEI: worker_group.py
# GEÄNDERTE DATEI: worker_group.py
import math
# HINWEIS: Importiert die Kachel-Typ Konstanten direkt
from map_manager import MapManager as MM

class WorkerGroup:
    
    # Status-Definitionen
    GOING_TO_RESOURCE = 1
    COLLECTING = 2
    RETURNING_TO_CAMP = 3
    DELIVERING = 4 
    IDLE = 5 # NEU: Warten im Lager (z.B. nachts)

    # Visuelle Einstellungen
    COLORS = {
        "wood": "#D2691E",  # Braun
        "stone": "#696969", # Dunkelgrau
        "food": "#34A853"   # NEU: Grün
    }
    
    # --- NEU: Bewegungs-Konstanten ---
    BASE_SPEED_PIXELS_SEC = 3.5 
    
    TERRAIN_MODIFIERS = {
        MM.WIESE: 1.0,
        MM.LAGER: 1.0,
        MM.WALD: 0.6,
        MM.STEINBRUCH: 0.8
    }
    
    LOAD_MODIFIER = 0.75
    LOAD_TERRAIN_MALUS_MULTIPLIER = 1.2

    def __init__(self, path_to_resource, resource_type, worker_count, capacity_per_worker, tile_size, on_delivery_callback, target_tile,
                 nahrung_rate_basis_sec, nahrung_rate_reise_sec, map_manager):
        
        self.path = path_to_resource 
        self.return_path = list(reversed(path_to_resource)) 
        
        self.resource_type = resource_type
        self.worker_count = worker_count
        self.capacity = worker_count * capacity_per_worker
        self.on_delivery = on_delivery_callback
        
        self.tile_size = tile_size
        
        self.target_tile = target_tile 
        # --- KORREKTUR (Fehler 2): Ziel-Koordinaten aus dem Pfad merken ---
        self.target_pos_grid = path_to_resource[-1]
        
        self.map_manager = map_manager
        
        self.color = self.COLORS.get(resource_type, "red")
        self.collect_time_sec = 5.0 
        
        # --- Nahrungsverbrauch ---
        self.nahrung_rate_basis_sec = nahrung_rate_basis_sec
        self.nahrung_rate_reise_sec = nahrung_rate_reise_sec
        self.current_nahrung_verbrauch_sec = 0 
        
        # --- KORREKTUR (Fehler 1): Produktionsrate initialisieren ---
        self.current_production_rate_sec = 0.0
        
        # Laufzeit-Variablen
        self.status = self.GOING_TO_RESOURCE
        self.collect_timer = 0.0
        self.cargo_amount = 0 
        
        start_pos_grid = self.path[0]
        self.pos_pixel = self._grid_to_pixel_center(start_pos_grid)
        
        self.current_path_segment = 1 
        self.target_pixel = self._get_target_pixel_from_path(self.path)

    def _grid_to_pixel_center(self, grid_pos):
        x = grid_pos[0] * self.tile_size + self.tile_size // 2
        y = grid_pos[1] * self.tile_size + self.tile_size // 2
        return [x, y] 

    def _get_target_pixel_from_path(self, current_path):
        if self.current_path_segment < len(current_path):
            grid_pos = current_path[self.current_path_segment]
            return self._grid_to_pixel_center(grid_pos)
        return None 
        
    def _go_to_status(self, new_status):
        """Hilfsfunktion, um den Status zu wechseln und Pfade zurückzusetzen."""
        self.status = new_status
        
        if new_status == self.GOING_TO_RESOURCE:
            self.current_path_segment = 1 
            self.target_pixel = self._get_target_pixel_from_path(self.path)
        
        elif new_status == self.RETURNING_TO_CAMP:
            self.current_path_segment = 1 
            self.target_pixel = self._get_target_pixel_from_path(self.return_path)
        
        elif new_status == self.COLLECTING:
            self.collect_timer = 0.0

    # --- GEÄNDERT: update-Signatur ---
    def update(self, tick_rate_s, time_manager):
        """Die Haupt-Logikschleife für die Gruppe, aufgerufen von main.py."""
        
        # --- KORREKTUR (Fehler 1): Produktionsrate standardmäßig zurücksetzen ---
        self.current_production_rate_sec = 0.0
        
        # --- NEU: Nacht-Logik ---
        is_night = (time_manager.time_of_day == 'NIGHT')
        
        # 1. Status-Übergänge bei Nacht
        if is_night:
            # Wenn sie unterwegs zum Sammeln sind, umkehren
            if self.status == self.GOING_TO_RESOURCE:
                self._go_to_status(self.RETURNING_TO_CAMP)
            
            # Wenn sie gerade sammeln, abbrechen und umkehren
            elif self.status == self.COLLECTING:
                self._go_to_status(self.RETURNING_TO_CAMP)
                # (Sie kehren mit self.cargo_amount zurück, was 0 sein sollte,
                # da sie den Timer nicht beendet haben)

            # Wenn sie DELIVERING sind (gerade angekommen), in IDLE wechseln
            elif self.status == self.DELIVERING:
                self.status = self.IDLE # Warten im Lager
        
        # 2. Status-Übergang bei Tag
        elif not is_night:
            # --- KORREKTUR (gemäß Flow 30.4a): ---
            # Wenn sie im Lager warten (IDLE) ODER gerade abgeliefert haben (DELIVERING),
            # sofort (wieder) losgehen.
            if self.status == self.IDLE or self.status == self.DELIVERING:
                self._go_to_status(self.GOING_TO_RESOURCE)
        
        # --- Ende Nacht-Logik ---

        
        # --- Dynamischen Nahrungsverbrauch berechnen ---
        # IDLE (Nachtruhe) verbraucht die Basis-Rate (wie im Lager)
        if self.status == self.GOING_TO_RESOURCE or self.status == self.RETURNING_TO_CAMP:
            aktuelle_rate_pro_kopf = self.nahrung_rate_reise_sec
        else:
            # Gilt für COLLECTING, DELIVERING und IDLE
            aktuelle_rate_pro_kopf = self.nahrung_rate_basis_sec
            
        self.current_nahrung_verbrauch_sec = aktuelle_rate_pro_kopf * self.worker_count
        
        
        # --- Status-basierte Aktionen ---
        
        if self.status == self.COLLECTING:
            # (Wird nachts nicht ausgeführt, da Status wechselt)
            
            # --- KORREKTUR (Fehler 1): Produktionsrate setzen ---
            # Berechnet die *potenzielle* Rate, solange gesammelt wird
            if self.collect_time_sec > 0:
                self.current_production_rate_sec = (self.capacity / self.collect_time_sec)
            
            self.collect_timer += tick_rate_s
            if self.collect_timer >= self.collect_time_sec:
                
                amount_to_collect = 0
                
                if self.resource_type == "wood":
                    amount_to_collect = min(self.capacity, self.target_tile.current_branches)
                    self.cargo_amount = amount_to_collect
                    self.target_tile.current_branches -= amount_to_collect
                    
                elif self.resource_type == "stone":
                    amount_to_collect = min(self.capacity, self.target_tile.small_stones)
                    self.cargo_amount = amount_to_collect
                    self.target_tile.small_stones -= amount_to_collect
                
                elif self.resource_type == "food":
                    amount_to_collect = min(self.capacity, self.target_tile.current_fruchtbestand)
                    self.cargo_amount = amount_to_collect
                    self.target_tile.current_fruchtbestand -= amount_to_collect
                
                # Sammeln beendet -> Rückweg antreten
                self._go_to_status(self.RETURNING_TO_CAMP)
        
        elif self.status == self.GOING_TO_RESOURCE or self.status == self.RETURNING_TO_CAMP:
            # In Bewegung: Bewegen und Ziel prüfen
            self._move(tick_rate_s)
            
        # (DELIVERING und IDLE sind passive Zustände, 
        # die oben oder in _on_target_reached gehandhabt werden)

    def _calculate_current_speed(self):
        """
        NEU: Berechnet die aktuelle Geschwindigkeit basierend auf 
        Terrain und Beladung.
        """
        
        current_path = self.path if self.status == self.GOING_TO_RESOURCE else self.return_path
        current_grid_pos_idx = self.current_path_segment - 1
        
        if not (0 <= current_grid_pos_idx < len(current_path)):
             current_grid_pos = current_path[0] 
        else:
             current_grid_pos = current_path[current_grid_pos_idx]
            
        tile = self.map_manager.get_tile_data(current_grid_pos[0], current_grid_pos[1])
        
        if tile is None:
            return self.BASE_SPEED_PIXELS_SEC

        terrain_mod = self.TERRAIN_MODIFIERS.get(tile.tile_type, 1.0)
        is_laden = (self.status == self.RETURNING_TO_CAMP)
        final_speed = self.BASE_SPEED_PIXELS_SEC
        
        if is_laden:
            final_speed *= self.LOAD_MODIFIER
            terrain_malus = 1.0 - terrain_mod
            amplified_malus = terrain_malus * self.LOAD_TERRAIN_MALUS_MULTIPLIER
            final_speed *= (1.0 - amplified_malus)
        else:
            final_speed *= terrain_mod
            
        return final_speed

    def _move(self, tick_rate_s):
        if self.target_pixel is None:
            return 

        dx = self.target_pixel[0] - self.pos_pixel[0] 
        dy = self.target_pixel[1] - self.pos_pixel[1]
        distance = math.sqrt(dx**2 + dy**2)
        
        current_speed_pps = self._calculate_current_speed()
        movement_this_tick = current_speed_pps * tick_rate_s
        
        if distance <= movement_this_tick:
            self.pos_pixel = list(self.target_pixel) 
            self._on_target_reached()
        else:
            norm_dx = dx / distance
            norm_dy = dy / distance
            
            self.pos_pixel[0] += norm_dx * movement_this_tick
            self.pos_pixel[1] += norm_dy * movement_this_tick
            
    def _on_target_reached(self):
        current_path = self.path if self.status == self.GOING_TO_RESOURCE else self.return_path
        
        self.current_path_segment += 1
        self.target_pixel = self._get_target_pixel_from_path(current_path)
        
        if self.target_pixel is None:
            if self.status == self.GOING_TO_RESOURCE:
                self._go_to_status(self.COLLECTING)
            
            elif self.status == self.RETURNING_TO_CAMP:
                self.status = self.DELIVERING
                
                self.on_delivery(self.resource_type, self.cargo_amount)
                self.cargo_amount = 0 
                
                # WICHTIG: Die update() Schleife kümmert sich jetzt
                # um den Übergang von DELIVERING zu IDLE (Nacht) 
                # oder GOING_TO_RESOURCE (Tag).
