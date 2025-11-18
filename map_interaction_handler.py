# DATEI: map_interaction_handler.py
# GEÄNDERTE DATEI: map_interaction_handler.py

from map_manager import MapManager
from worker_group import WorkerGroup 
from map_window import MapWindow # Wird für TILE_SIZE benötigt
import constants as const # NEUER IMPORT

class MapInteractionHandler:
    def __init__(self, game, ui_manager):
        self.game = game
        self.ui_manager = ui_manager

    def set_ui_manager(self, ui_manager):
        """Injiziert den UI-Manager."""
        self.ui_manager = ui_manager

    # --- Methoden zur Kartenauswahl ---
    
    def start_nahrungssammler_selection(self):
        """Startet den Auswahlprozess für Nahrungssammler."""
        game = self.game
        try:
            amount_to_assign = int(self.ui_manager.overview_tab.nahrungssammler_assign_var.get()) 
        except ValueError:
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Ungültige Zahl.")
            return

        if amount_to_assign <= 0:
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Wähle mindestens 1 Arbeiter.")
            return
            
        if amount_to_assign > game.unassigned_nahrungssammler: 
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Nicht genügend freie Nahrungssammler.") 
            return
            
        game.selection_mode = "food"
        game.selection_amount = amount_to_assign 
        self.ui_manager.open_map() 
        self.ui_manager.add_to_log(f"Auswahl läuft: {game.selection_amount} Nahrungssammler. Klicke auf eine Kachel mit Früchten (Wald, Wiese, ...).")

    def start_holzsammler_selection(self): 
        game = self.game
        try:
            amount_to_assign = int(self.ui_manager.overview_tab.holzsammler_assign_var.get()) 
        except ValueError:
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Ungültige Zahl.")
            return

        if amount_to_assign <= 0:
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Wähle mindestens 1 Arbeiter.")
            return
            
        if amount_to_assign > game.unassigned_holzsammler: 
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Nicht genügend freie Holzsammler.") 
            return
            
        game.selection_mode = "wood"
        game.selection_amount = amount_to_assign 
        self.ui_manager.open_map() 
        self.ui_manager.add_to_log(f"Auswahl läuft: {game.selection_amount} Holzsammler. Klicke auf eine WALD-Kachel.") 
        
    def start_steinsammler_selection(self): 
        game = self.game
        try:
            amount_to_assign = int(self.ui_manager.overview_tab.steinsammler_assign_var.get()) 
        except ValueError:
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Ungültige Zahl.")
            return

        if amount_to_assign <= 0:
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Wähle mindestens 1 Arbeiter.")
            return
            
        if amount_to_assign > game.unassigned_steinsammler: 
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Nicht genügend freie Steinsammler.") 
            return
            
        game.selection_mode = "stone"
        game.selection_amount = amount_to_assign 
        self.ui_manager.open_map() 
        self.ui_manager.add_to_log(f"Auswahl läuft: {game.selection_amount} Steinsammler. Klicke auf einen STEINBRUCH.") 

    def on_map_tile_selected(self, x, y):
        game = self.game
        if x is None and y is None:
            if game.selection_mode:
                self.ui_manager.add_to_log("Auswahl durch Rechtsklick abgebrochen.")
            game.selection_mode = None
            game.selection_amount = 0 
            return

        if game.selection_mode is None:
            return
            
        current_mode = game.selection_mode
        game.selection_mode = None 
        
        worker_count = game.selection_amount 
        
        tile_data = game.map_manager.get_tile_data(x, y)
        if tile_data is None:
            return 
        
        tile_type = tile_data.tile_type
        target_pos = (x, y)
        start_pos = game.map_manager.lager_pos

        is_valid_target = False
        error_msg = ""
        capacity_per_worker = 0
        
        # --- NEU: Hierarchischer Nahrungsverbrauch ---
        nahrung_basis_rate = 0.0
        nahrung_reise_rate = 0.0
        
        if current_mode == "wood":
            if tile_type == MapManager.WALD:
                is_valid_target = True
                capacity_per_worker = game.holzsammler_capacity
                # --- KORREKTUR: Greift auf const zu ---
                nahrung_basis_rate = const.NAHRUNG_VERBRAUCH_WOOD_SAMMLER_BASIS_SEC
                nahrung_reise_rate = const.NAHRUNG_VERBRAUCH_WOOD_SAMMLER_REISE_SEC
            else:
                error_msg = "Ungültiges Ziel: Bitte wähle eine WALD-Kachel."
                
        elif current_mode == "stone":
            if tile_type == MapManager.STEINBRUCH:
                is_valid_target = True
                capacity_per_worker = game.steinsammler_capacity
                # --- KORREKTUR: Greift auf const zu ---
                nahrung_basis_rate = const.NAHRUNG_VERBRAUCH_STONE_SAMMLER_BASIS_SEC
                nahrung_reise_rate = const.NAHRUNG_VERBRAUCH_STONE_SAMMLER_REISE_SEC
            else:
                error_msg = "Ungültiges Ziel: Bitte wähle eine STEINBRUCH-Kachel."
        
        elif current_mode == "food":
            if tile_type in (MapManager.WALD, MapManager.WIESE, MapManager.STEINBRUCH):
                is_valid_target = True
                capacity_per_worker = game.nahrungssammler_capacity
                # --- KORREKTUR: Greift auf const zu ---
                nahrung_basis_rate = const.NAHRUNG_VERBRAUCH_FOOD_SAMMLER_BASIS_SEC
                nahrung_reise_rate = const.NAHRUNG_VERBRAUCH_FOOD_SAMMLER_REISE_SEC
            else:
                error_msg = "Ungültiges Ziel: Wähle einen Wald, eine Wiese oder einen Steinbruch."

        if not is_valid_target:
            self.ui_manager.add_to_log(error_msg) 
            game.selection_amount = 0 
            return

        # (Prüfungen auf leere Felder bleiben gleich)
        if current_mode == "wood" and tile_data.current_branches <= 0:
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Auf dieser Kachel liegen keine Äste.")
            game.selection_amount = 0 
            return
        elif current_mode == "stone" and tile_data.small_stones <= 0: 
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Diese Rohstoffquelle ist erschöpft.") 
            game.selection_amount = 0 
            return
        elif current_mode == "food" and tile_data.current_fruchtbestand <= 0:
            self.ui_manager.add_to_log("Zuweisung fehlgeschlagen: Auf dieser Kachel gibt es keine Früchte.")
            game.selection_amount = 0 
            return

        path = game.map_manager.find_path(start_pos, target_pos)
        
        if path is None:
            self.ui_manager.add_to_log(f"Zuweisung fehlgeschlagen: Kein Pfad zu ({x}, {y}) gefunden.") 
            game.selection_amount = 0 
            return
            
        new_group = WorkerGroup(
            path_to_resource=path,
            resource_type=current_mode,
            worker_count=worker_count, 
            capacity_per_worker=capacity_per_worker,
            tile_size=MapWindow.TILE_SIZE,
            on_delivery_callback=game.on_resource_delivered, 
            target_tile=tile_data,
            # --- GEÄNDERT: Übergibt die spezifischen Raten ---
            nahrung_rate_basis_sec=nahrung_basis_rate,
            nahrung_rate_reise_sec=nahrung_reise_rate,
            map_manager=game.map_manager
        )
        
        game.worker_groups.append(new_group)
        self.ui_manager.add_to_log(f"{worker_count} Arbeiter zu Kachel ({x}, {y}) entsandt.")
        
        if current_mode == "wood":
            game.unassigned_holzsammler -= worker_count 
            self.ui_manager.overview_tab.holzsammler_assign_var.set('0') 
        elif current_mode == "stone":
            game.unassigned_steinsammler -= worker_count 
            self.ui_manager.overview_tab.steinsammler_assign_var.set('0') 
        elif current_mode == "food":
            game.unassigned_nahrungssammler -= worker_count
            self.ui_manager.overview_tab.nahrungssammler_assign_var.set('0')
        
        game.selection_amount = 0 

        if self.ui_manager.map_window_instance:
            self.ui_manager.map_window_instance.window.lift()

    # --- Rechtsklick-Management ---
    def get_groups_on_tile(self, tile_data):
        game = self.game
        if tile_data is None:
            return []
        return [group for group in game.worker_groups if group.target_tile == tile_data]

    def on_map_tile_right_click(self, x, y, event):
        game = self.game
        game.selection_mode = None
        
        tile_data = game.map_manager.get_tile_data(x, y)
        if tile_data is None or tile_data.tile_type == MapManager.LAGER:
            return 

        groups_on_tile = self.get_groups_on_tile(tile_data)
        if not groups_on_tile:
            return

        resource_type = groups_on_tile[0].resource_type
        free_workers_of_type = 0
        if resource_type == "wood":
            free_workers_of_type = game.unassigned_holzsammler 
        elif resource_type == "stone":
            free_workers_of_type = game.unassigned_steinsammler
        elif resource_type == "food": 
            free_workers_of_type = game.unassigned_nahrungssammler
            
        can_merge = (len(groups_on_tile) >= 1 and free_workers_of_type > 0) or (len(groups_on_tile) > 1)
        can_recall = True 

        game.context_menu.entryconfigure(
            "Alle Gruppen fusionieren", 
            command=lambda: self.merge_groups_on_tile(tile_data, groups_on_tile, x, y),
            state='normal' if can_merge else 'disabled'
        )
        game.context_menu.entryconfigure(
            "Alle Arbeiter zurückrufen", 
            command=lambda: self.recall_workers_from_tile(tile_data, groups_on_tile),
            state='normal' if can_recall else 'disabled'
        )
        
        try:
            game.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            game.context_menu.grab_release()

    def recall_workers_from_tile(self, tile_data, groups_on_tile):
        game = self.game
        if not groups_on_tile:
            return

        resource_type = groups_on_tile[0].resource_type
        total_recalled_workers = 0
        total_cargo_delivered = 0
        
        for group in groups_on_tile[:]: 
            total_recalled_workers += group.worker_count
            
            if group.status == WorkerGroup.RETURNING_TO_CAMP:
                total_cargo_delivered += group.cargo_amount
                
            game.worker_groups.remove(group)
            
        if resource_type == "wood":
            game.unassigned_holzsammler += total_recalled_workers 
        elif resource_type == "stone":
            game.unassigned_steinsammler += total_recalled_workers 
        elif resource_type == "food": 
            game.unassigned_nahrungssammler += total_recalled_workers
            
        game.on_resource_delivered(resource_type, total_cargo_delivered)
        
        self.ui_manager.add_to_log(f"Zurückgerufen: {total_recalled_workers} Arbeiter. Fracht abgeliefert: {int(total_cargo_delivered)}")

    def merge_groups_on_tile(self, tile_data, groups_on_tile, x, y):
        game = self.game
        resource_type = groups_on_tile[0].resource_type
        
        free_workers_of_type = 0
        if resource_type == "wood":
            free_workers_of_type = game.unassigned_holzsammler 
        elif resource_type == "stone":
            free_workers_of_type = game.unassigned_steinsammler 
        elif resource_type == "food": 
             free_workers_of_type = game.unassigned_nahrungssammler
            
        if len(groups_on_tile) < 2 and free_workers_of_type == 0:
            self.ui_manager.add_to_log("Fusionieren nicht möglich: Mind. 2 Gruppen oder freie Arbeiter nötig.")
            return

        total_workers = 0
        total_cargo_delivered = 0
        
        for group in groups_on_tile[:]: 
            total_workers += group.worker_count
            if group.status == WorkerGroup.RETURNING_TO_CAMP:
                total_cargo_delivered += group.cargo_amount
            game.worker_groups.remove(group)
            
        game.on_resource_delivered(resource_type, total_cargo_delivered)
        
        capacity_per_worker = 0
        
        # --- NEU: Hierarchischer Nahrungsverbrauch (auch beim Fusionieren) ---
        nahrung_basis_rate = 0.0
        nahrung_reise_rate = 0.0
        
        if resource_type == "wood":
            total_workers += game.unassigned_holzsammler 
            game.unassigned_holzsammler = 0 
            capacity_per_worker = game.holzsammler_capacity
            # --- KORREKTUR: Greift auf const zu ---
            nahrung_basis_rate = const.NAHRUNG_VERBRAUCH_WOOD_SAMMLER_BASIS_SEC
            nahrung_reise_rate = const.NAHRUNG_VERBRAUCH_WOOD_SAMMLER_REISE_SEC
            
        elif resource_type == "stone":
            total_workers += game.unassigned_steinsammler 
            game.unassigned_steinsammler = 0 
            capacity_per_worker = game.steinsammler_capacity
            # --- KORREKTUR: Greift auf const zu ---
            nahrung_basis_rate = const.NAHRUNG_VERBRAUCH_STONE_SAMMLER_BASIS_SEC
            nahrung_reise_rate = const.NAHRUNG_VERBRAUCH_STONE_SAMMLER_REISE_SEC
            
        elif resource_type == "food": 
            total_workers += game.unassigned_nahrungssammler
            game.unassigned_nahrungssammler = 0
            capacity_per_worker = game.nahrungssammler_capacity
            # --- KORREKTUR: Greift auf const zu ---
            nahrung_basis_rate = const.NAHRUNG_VERBRAUCH_FOOD_SAMMLER_BASIS_SEC
            nahrung_reise_rate = const.NAHRUNG_VERBRAUCH_FOOD_SAMMLER_REISE_SEC
            
        path = game.map_manager.find_path(game.map_manager.lager_pos, (x, y))
        if path is None:
            self.ui_manager.add_to_log(f"Fehler bei Fusion auf ({x},{y}): Pfad nicht gefunden. Arbeiter zurückgerufen.")
            if resource_type == "wood":
                game.unassigned_holzsammler = total_workers 
            elif resource_type == "stone":
                game.unassigned_steinsammler = total_workers
            elif resource_type == "food": 
                game.unassigned_nahrungssammler = total_workers
            return

        new_group = WorkerGroup(
            path_to_resource=path,
            resource_type=resource_type,
            worker_count=total_workers,
            capacity_per_worker=capacity_per_worker,
            tile_size=MapWindow.TILE_SIZE,
            on_delivery_callback=game.on_resource_delivered,
            target_tile=tile_data,
            # --- GEÄNDERT: Übergibt die spezifischen Raten ---
            nahrung_rate_basis_sec=nahrung_basis_rate,
            nahrung_rate_reise_sec=nahrung_reise_rate,
            map_manager=game.map_manager
        )
        game.worker_groups.append(new_group)
        self.ui_manager.add_to_log(f"Fusioniert: {total_workers} Arbeiter zu einer Gruppe auf ({x}, {y}).")


    # --- Tooltip-Daten ---
    # (Dieser Abschnitt bleibt unverändert, da er nur Daten liest)
    
    def get_workers_assigned_to_tile(self, x, y):
        game = self.game
        target_pos = (x, y)
        total_workers = 0
        tile_data = game.map_manager.get_tile_data(x, y) 
        if tile_data is None:
            return 0
        
        for group in game.worker_groups:
            if group.target_tile == tile_data: 
                total_workers += group.worker_count
        return total_workers

    def on_map_tile_hover(self, x, y):
        game = self.game
        tile_data = game.map_manager.get_tile_data(x, y)
        if tile_data is None:
            return "" 

        tile_name = game.map_manager.TILE_NAMES.get(tile_data.tile_type, "Unbekannt")
        info_lines = [f"{tile_name} ({x}, {y})"]
        
        worker_count = self.get_workers_assigned_to_tile(x, y)
        info_lines.append(f"Zugewiesene Arbeiter: {worker_count}")
        
        # --- Ressourcen-Sektion ---
        if tile_data.max_fruchtbestand > 0:
             info_lines.append(f"Früchte: {int(tile_data.current_fruchtbestand)}/{int(tile_data.max_fruchtbestand)}")
        
        if tile_data.tile_type == MapManager.WALD:
            info_lines.append(f"Sammelbare Äste: {int(tile_data.current_branches)}/{int(tile_data.max_branches)}")
        elif tile_data.tile_type == MapManager.STEINBRUCH:
            info_lines.append(f"Kleinstein: {int(tile_data.small_stones)}/{int(tile_data.max_small_stones)}")
        
        # --- Boden-Sektion ---
        info_lines.append("--- Boden ---")
        info_lines.append(f"Temperatur: {tile_data.soil_temperature_celsius:.1f}°C")
        info_lines.append(f"Feuchtigkeit: {tile_data.soil_moisture_percent * 100:.0f}%")
        
        if tile_data.base_frucht_regeneration_rate > 0:
            info_lines.append(f"Fruchtbarkeit: {tile_data.soil_fertility_percent * 100:.0f}%")
            
            n_pct = tile_data.soil_nutrients_N * 100
            p_pct = tile_data.soil_nutrients_P * 100
            k_pct = tile_data.soil_nutrients_K * 100
            info_lines.append(f"Nährstoffe (N/P/K): {n_pct:.0f}%/{p_pct:.0f}%/{k_pct:.0f}%")
            
            eff_rate_sec = tile_data.effective_frucht_regeneration_rate
            eff_rate_min = eff_rate_sec * 60
            info_lines.append(f"Eff. Frucht-Rate: {eff_rate_min:.1f}/min")

            
        return "\n".join(info_lines)
