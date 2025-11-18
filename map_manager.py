# GEÄNDERTE DATEI: map_manager.py
import random
import collections 
from tile import Tile 

class MapManager:
    # Kachel-Typen
    WIESE = 0
    WALD = 1
    LAGER = 2
    STEINBRUCH = 3 
    
    # Lesbare Namen für Kachel-Typen
    TILE_NAMES = {
        WIESE: "Wiese",
        WALD: "Wald",
        LAGER: "Lager",
        STEINBRUCH: "Steinbruch"
    }
    
    # BALANCING (Werte für Früchte/Stein bleiben groß)
    DEFAULT_RESOURCES = {
        WALD: 1000,
        STEINBRUCH: 10000,
        WIESE: 0,
        LAGER: 0
    }
    
    # BALANCING (Äste)
    DEFAULT_WALD_MAX_BRANCHES = 800
    DEFAULT_WALD_BRANCH_RATE = 0.02 # (Stark reduziert)
    
    # Standard-Einstellungen für Steinbruch-Kacheln
    DEFAULT_STEINBRUCH_STONE_BLOCKS = 100
    
    # Standard-Einstellungen für Lager (Früchte)
    DEFAULT_LAGER_FRUECHTE = 2000
    DEFAULT_LAGER_FRUECHTE_REGEN_RATE = 0.5

    # Standard-Einstellungen für Früchte auf der Karte
    DEFAULT_FRUECHTE_WALD = 4000
    DEFAULT_FRUECHTE_WALD_REGEN_RATE = 0.2
    
    DEFAULT_FRUECHTE_WIESE = 3000
    DEFAULT_FRUECHTE_WIESE_REGEN_RATE = 0.1
    
    DEFAULT_FRUECHTE_STEINBRUCH = 1000
    DEFAULT_FRUECHTE_STEINBRUCH_REGEN_RATE = 0.02
    
    # Standard-Bodenzustand
    DEFAULT_SOIL_TEMP = 15.0
    DEFAULT_SOIL_MOISTURE = 0.5
    DEFAULT_SOIL_NUTRIENT_N = 0.6
    DEFAULT_SOIL_NUTRIENT_P = 0.6
    DEFAULT_SOIL_NUTRIENT_K = 0.6

    def __init__(self, width, height):
        self.width = width
        self.height = height
        
        self.lager_pos = (width // 2, height // 2)
        
        self.grid = [[Tile(self.WIESE, 
                           current_fruchtbestand=self.DEFAULT_FRUECHTE_WIESE,
                           max_fruchtbestand=self.DEFAULT_FRUECHTE_WIESE,
                           frucht_regeneration_rate=self.DEFAULT_FRUECHTE_WIESE_REGEN_RATE,
                           soil_temperature_celsius=self.DEFAULT_SOIL_TEMP,
                           soil_moisture_percent=self.DEFAULT_SOIL_MOISTURE,
                           soil_nutrients_N=self.DEFAULT_SOIL_NUTRIENT_N,
                           soil_nutrients_P=self.DEFAULT_SOIL_NUTRIENT_P,
                           soil_nutrients_K=self.DEFAULT_SOIL_NUTRIENT_K
                           ) for _ in range(width)] for _ in range(height)]
        
        self._generate_map()

    def _generate_map(self):
        """Füllt das Grid mit Terrain durch Instanziieren von Tile-Objekten."""
        
        # 1. Wälder generieren
        num_forest_seeds = 7
        steps_per_seed = 200
        self._run_drunkards_walk(num_forest_seeds, steps_per_seed, self.WALD)

        # 2. Steinbrüche generieren
        num_stone_seeds = 5  
        steps_per_seed_stone = 100 
        self._run_drunkards_walk(num_stone_seeds, steps_per_seed_stone, self.STEINBRUCH)

        # 3. Lager platzieren (überschreibt das Tile an der Position)
        lx, ly = self.lager_pos
        self.grid[ly][lx] = Tile(
            self.LAGER,
            current_fruchtbestand=self.DEFAULT_LAGER_FRUECHTE,
            max_fruchtbestand=self.DEFAULT_LAGER_FRUECHTE,
            frucht_regeneration_rate=self.DEFAULT_LAGER_FRUECHTE_REGEN_RATE,
            soil_temperature_celsius=self.DEFAULT_SOIL_TEMP,
            soil_moisture_percent=0.6,
            soil_nutrients_N=0.8,
            soil_nutrients_P=0.8,
            soil_nutrients_K=0.8
        )

    def _run_drunkards_walk(self, num_seeds, steps_per_seed, tile_type):
        """Hilfsfunktion: Erstellt Tile-Objekte basierend auf dem Drunkard's Walk."""
        
        base_amount = self.DEFAULT_RESOURCES.get(tile_type, 0)
        
        for _ in range(num_seeds):
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)
            
            for _ in range(steps_per_seed):
                if 0 <= x < self.width and 0 <= y < self.height:
                    
                    current_tile = self.grid[y][x]
                    
                    if current_tile.tile_type != self.LAGER:
                         
                        if tile_type == self.WALD:
                            self.grid[y][x] = Tile(
                                tile_type,
                                tree_count=self.DEFAULT_RESOURCES[self.WALD],
                                max_branches=self.DEFAULT_WALD_MAX_BRANCHES,
                                branch_production_rate=self.DEFAULT_WALD_BRANCH_RATE,
                                current_fruchtbestand=self.DEFAULT_FRUECHTE_WALD,
                                max_fruchtbestand=self.DEFAULT_FRUECHTE_WALD,
                                frucht_regeneration_rate=self.DEFAULT_FRUECHTE_WALD_REGEN_RATE,
                                soil_temperature_celsius=self.DEFAULT_SOIL_TEMP,
                                soil_moisture_percent=self.DEFAULT_SOIL_MOISTURE + 0.1,
                                soil_nutrients_N=self.DEFAULT_SOIL_NUTRIENT_N + 0.1,
                                soil_nutrients_P=self.DEFAULT_SOIL_NUTRIENT_P,
                                soil_nutrients_K=self.DEFAULT_SOIL_NUTRIENT_K + 0.1
                            )
                        elif tile_type == self.STEINBRUCH:
                             self.grid[y][x] = Tile(
                                 tile_type,
                                 small_stones=base_amount,
                                 max_small_stones=base_amount,
                                 stone_blocks=self.DEFAULT_STEINBRUCH_STONE_BLOCKS,
                                 max_stone_blocks=self.DEFAULT_STEINBRUCH_STONE_BLOCKS,
                                 current_fruchtbestand=self.DEFAULT_FRUECHTE_STEINBRUCH,
                                 max_fruchtbestand=self.DEFAULT_FRUECHTE_STEINBRUCH,
                                 frucht_regeneration_rate=self.DEFAULT_FRUECHTE_STEINBRUCH_REGEN_RATE,
                                 soil_temperature_celsius=self.DEFAULT_SOIL_TEMP + 1.0,
                                 soil_moisture_percent=self.DEFAULT_SOIL_MOISTURE - 0.2,
                                 soil_nutrients_N=self.DEFAULT_SOIL_NUTRIENT_N - 0.3,
                                 soil_nutrients_P=self.DEFAULT_SOIL_NUTRIENT_P - 0.3,
                                 soil_nutrients_K=self.DEFAULT_SOIL_NUTRIENT_K - 0.3
                             )
                         
                dx, dy = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
                x += dx
                y += dy
                
                x = max(0, min(x, self.width - 1))
                y = max(0, min(y, self.height - 1))

    def get_tile(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x].tile_type 
        return None 
        
    def get_tile_data(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x] 
        return None

    def find_path(self, start_pos, end_pos):
        # --- GEÄNDERT: BFS (Breadth-First Search) mit 8 Richtungen (inkl. Diagonal) ---
        
        queue = collections.deque( [ (start_pos, [start_pos]) ] )
        visited = set()
        visited.add(start_pos)

        while queue:
            current_pos, path = queue.popleft()

            if current_pos == end_pos:
                return path 

            cx, cy = current_pos
            
            # (Alt: [(0, 1), (0, -1), (1, 0), (-1, 0)])
            # Neu: 8 Richtungen
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]:
                next_x, next_y = cx + dx, cy + dy
                next_pos = (next_x, next_y)

                if (0 <= next_x < self.width and 
                    0 <= next_y < self.height and 
                    next_pos not in visited):
                    
                    # HINWEIS: Wir prüfen hier (noch) nicht, ob Diagonalen
                    # "durch Wände" blockiert sind. Bei Kacheln ist das OK.
                    
                    visited.add(next_pos)
                    new_path = list(path) 
                    new_path.append(next_pos)
                    queue.append( (next_pos, new_path) )
        
        return None
