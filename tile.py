# GEÄNDERTE DATEI: tile.py
import math

class Tile:
    """
    Speichert den Zustand einer einzelnen Kachel auf der Karte.
    Jede Kachel kann jetzt potenziell Früchte tragen und regenerieren.
    
    NEU: Enthält jetzt auch eine detaillierte Simulation des Bodenzustands,
    die von Wetter und Zeit beeinflusst wird (aufgerufen von main.game_loop).
    """
    
    # --- NEU: Bodenphysik-Konstanten ---
    
    # Wie schnell gleicht sich der Boden an die Lufttemperatur an (Faktor pro Sekunde)
    SOIL_TEMP_ADJUST_RATE_S = 0.00005 
    # Wie stark beeinflusst direkte Sonneneinstrahlung die Bodentemperatur (Grad C pro 1000 W/m²)
    SOIL_TEMP_SOLAR_FACTOR = 0.00002
    
    # Verdunstungsrate (Prozent Feuchtigkeit pro Sekunde bei "Standard"-Bedingungen)
    # --- BALANCING-ANPASSUNG: Rate stark reduziert (Faktor 100) ---
    BASE_EVAPORATION_RATE_S = 0.000005 # 0.0005% pro Sekunde
    # Wie stark beeinflusst Wind die Verdunstung (Multiplikator)
    EVAPORATION_WIND_FACTOR = 1.5
    # Wie stark beeinflusst die Luftfeuchtigkeit die Verdunstung (niedriger = mehr Verdunstung)
    EVAPORATION_HUMIDITY_FACTOR = 1.2
    
    # Nährstoffverbrauch (NPK-Einheiten) pro 1.0 regenerierten Früchten
    NUTRIENT_COST_PER_FRUIT = {
        'N': 0.001,
        'P': 0.0005,
        'K': 0.0008
    }
    # Maximale Nährstoffmenge (0.0 - 1.0)
    MAX_NUTRIENT_VALUE = 1.0
    # Nährstoff-Regeneration (Verrottung) pro Sekunde, wenn feucht
    NUTRIENT_REGEN_RATE_S = 0.000001
    
    
    def __init__(self, tile_type, **kwargs):
        import map_manager 
        
        self.tile_type = tile_type
        
        # --- Standard-Attribute für alle Kacheln ---
        self.tree_count = 0
        self.max_branches = 0
        self.branch_production_rate = 0
        self.current_branches = 0.0

        self.small_stones = 0
        self.max_small_stones = 0
        self.stone_blocks = 0
        self.max_stone_blocks = 0
        
        # --- Früchte-Attribute (ersetzt Wildbestand) ---
        self.current_fruchtbestand = kwargs.get('current_fruchtbestand', 0)
        self.max_fruchtbestand = kwargs.get('max_fruchtbestand', 0)
        
        # HINWEIS: frucht_regeneration_rate wird zur *Basis*-Rate (Idealbedingungen)
        self.base_frucht_regeneration_rate = kwargs.get('frucht_regeneration_rate', 0)
        
        # --- NEU: Bodenzustand-Attribute ---
        self.soil_temperature_celsius = kwargs.get('soil_temperature_celsius', 15.0)
        # Bodenfeuchtigkeit (0.0 = Staubtrocken, 1.0 = Gesättigt/Schlamm)
        self.soil_moisture_percent = kwargs.get('soil_moisture_percent', 0.5) # 50% Start
        
        # Nährstoffe (0.0 - 1.0)
        self.soil_nutrients_N = kwargs.get('soil_nutrients_N', 0.5) # Stickstoff
        self.soil_nutrients_P = kwargs.get('soil_nutrients_P', 0.5) # Phosphor
        self.soil_nutrients_K = kwargs.get('soil_nutrients_K', 0.5) # Kalium
        
        # --- NEU: Abgeleitete Werte (werden in update() berechnet) ---
        self.effective_frucht_regeneration_rate = 0.0
        self.soil_fertility_percent = 0.0
        
        
        # --- Überschreiben mit Typ-spezifischen Werten ---
        if tile_type == map_manager.MapManager.WALD:
            self.tree_count = kwargs.get('tree_count', 0)
            self.max_branches = kwargs.get('max_branches', 0)
            self.branch_production_rate = kwargs.get('branch_production_rate', 0)
        
        elif tile_type == map_manager.MapManager.STEINBRUCH:
            self.small_stones = kwargs.get('small_stones', 0)     
            self.max_small_stones = kwargs.get('max_small_stones', 0)
            self.stone_blocks = kwargs.get('stone_blocks', 0)     
            self.max_stone_blocks = kwargs.get('max_stone_blocks', 0)
            
        # Lager und Wiese verwenden nur die Standard-Frucht-Attribute (via kwargs)
        
    def _clamp(self, value, min_val, max_val):
        """Hilfsfunktion, um Werte in einem Bereich zu halten."""
        return max(min_val, min(value, max_val))

    def update(self, tick_rate_s, weather_manager, time_manager):
        """
        Wird von main.game_loop für jede Kachel aufgerufen.
        Generiert passive Ressourcen (z.B. Äste, Früchte).
        
        NEU: Simuliert den Bodenzustand (Temp, Feuchte, Fruchtbarkeit)
        basierend auf dem globalen Wetter.
        """
        import map_manager
        
        # --- 1. Bodensimulation (vor Ressourcengenerierung) ---
        
        # 1a. Bodentemperatur aktualisieren
        self._update_soil_temperature(tick_rate_s, weather_manager)
        
        # 1b. Bodenfeuchtigkeit aktualisieren (Regen vs. Verdunstung)
        self._update_soil_moisture(tick_rate_s, weather_manager)
        
        # 1c. Nährstoffe und Fruchtbarkeit aktualisieren (Basis für Regeneration)
        # (Wird in Schritt 2b vor der Regeneration berechnet)
        
        
        # --- 2. Ressourcen-Regeneration (hängt von Bodensimulation ab) ---
        
        if self.tile_type == map_manager.MapManager.WALD:
            # Bäume produzieren Äste (unabhängig vom Boden, vorerst)
            produced = self.tree_count * self.branch_production_rate * tick_rate_s
            self.current_branches = min(self.max_branches, self.current_branches + produced)
            
        # --- 2b. Früchte regenerieren (abhängig von der Bodenfruchtbarkeit) ---
        if self.base_frucht_regeneration_rate > 0:
            
            # Berechne die aktuelle (effektive) Fruchtbarkeit
            self._update_fertility_and_regeneration_rate()
            
            # Regeneriere Früchte basierend auf der *effektiven* Rate
            regenerated_fruits = self.effective_frucht_regeneration_rate * tick_rate_s
            
            # Verbrauche Nährstoffe basierend auf der Regeneration
            if regenerated_fruits > 0:
                self._consume_nutrients(regenerated_fruits)
            
            self.current_fruchtbestand = min(self.max_fruchtbestand, self.current_fruchtbestand + regenerated_fruits)
        else:
            self.effective_frucht_regeneration_rate = 0.0
            self.soil_fertility_percent = 0.0

        # --- 3. Nährstoff-Regeneration (langsam, passiv) ---
        # (Nur wenn Boden nicht staubtrocken ist)
        if self.soil_moisture_percent > 0.05:
            regen_amount = self.NUTRIENT_REGEN_RATE_S * tick_rate_s
            self.soil_nutrients_N = min(self.MAX_NUTRIENT_VALUE, self.soil_nutrients_N + regen_amount * 0.5) # N regeneriert langsamer
            self.soil_nutrients_P = min(self.MAX_NUTRIENT_VALUE, self.soil_nutrients_P + regen_amount)
            self.soil_nutrients_K = min(self.MAX_NUTRIENT_VALUE, self.soil_nutrients_K + regen_amount)


    def _update_soil_temperature(self, tick_rate_s, weather_manager):
        """Passt die Bodentemperatur langsam an die Lufttemperatur und Sonne an."""
        
        # Zieltemperatur = Lufttemperatur
        target_temp = weather_manager.current_temperature_celsius
        
        # Direkte Sonneneinstrahlung erhöht die Zieltemperatur
        solar_rad = weather_manager.current_solar_radiation_w_m2
        if solar_rad > 0:
            # Annahme: 1000 W/m² (starke Sonne) erhöht das Ziel um 10°C
            solar_bonus = (solar_rad / 1000.0) * 10.0 
            target_temp += solar_bonus
            
        # Interpolation (Angleichung)
        delta_temp = target_temp - self.soil_temperature_celsius
        adjust_amount = delta_temp * self.SOIL_TEMP_ADJUST_RATE_S * tick_rate_s
        
        self.soil_temperature_celsius += adjust_amount

    def _update_soil_moisture(self, tick_rate_s, weather_manager):
        """Erhöht Feuchtigkeit durch Regen, reduziert durch Verdunstung."""
        
        # 1. Zufuhr (Niederschlag)
        # (Niederschlag ist in mm/Stunde, wir brauchen mm/Sekunde)
        precip_mm_s = weather_manager.current_precipitation_mm_hr / 3600.0
        # (Wir definieren 10mm/s als Faktor 1.0 (Sättigung). Sehr grobe Schätzung.)
        moisture_gain = (precip_mm_s / 10.0) * tick_rate_s
        
        # 2. Abfuhr (Verdunstung)
        
        # Basis-Verdunstung (skaliert mit Bodentemperatur, aber nur wenn > 0)
        temp_factor = max(0, self.soil_temperature_celsius / 20.0) # 1.0 bei 20°C
        
        # Wind-Faktor (stärkerer Wind trocknet schneller)
        # (Wind 0-40 km/h -> Faktor 1.0 bis 1.0 + 1.5)
        wind_factor = 1.0 + (weather_manager.current_wind_speed_kmh / 40.0 * self.EVAPORATION_WIND_FACTOR)
        
        # Luftfeuchtigkeits-Faktor (trockene Luft trocknet schneller)
        # (Luftfeuchte 100% -> Faktor 1.0, Luftfeuchte 0% -> Faktor 1.0 + 1.2)
        humidity_factor = 1.0 + ((100.0 - weather_manager.current_humidity_percent) / 100.0 * self.EVAPORATION_HUMIDITY_FACTOR)

        # Gesamt-Verdunstung (nur wenn Boden überhaupt feucht ist)
        evaporation_loss = (self.BASE_EVAPORATION_RATE_S * temp_factor * wind_factor * humidity_factor * tick_rate_s)
        
        # Nur verdunsten, wenn es nicht stark regnet
        if moisture_gain > evaporation_loss:
            evaporation_loss = 0 # Regen "gewinnt"
        
        # 3. Anwenden
        self.soil_moisture_percent += moisture_gain
        self.soil_moisture_percent -= evaporation_loss
        
        # 4. Klemmen (0.0 bis 1.0)
        self.soil_moisture_percent = self._clamp(self.soil_moisture_percent, 0.0, 1.0)

    def _update_fertility_and_regeneration_rate(self):
        """Berechnet die Fruchtbarkeit (0-1) und die effektive Regenerationsrate."""
        
        # 1. Feuchtigkeits-Faktor (Ideal bei 40-80%)
        # (Zu trocken (<10%) oder zu nass (>95%) ist schlecht)
        moisture = self.soil_moisture_percent
        if moisture < 0.1:
            moisture_factor = 0.1 # Sehr schlecht
        elif moisture > 0.95:
            moisture_factor = 0.3 # Zu nass
        elif moisture < 0.4:
            # Ansteigend von 0.1 bis 0.4
            moisture_factor = 0.1 + (moisture - 0.1) * (0.9 / 0.3) # Skaliert 0.1-0.4 -> 0.1-1.0
        else:
            # Abfallend von 0.4 bis 0.95
            moisture_factor = 1.0 - (moisture - 0.4) * (0.7 / 0.55) # Skaliert 0.4-0.95 -> 1.0-0.3
        
        moisture_factor = self._clamp(moisture_factor, 0.0, 1.0)

        # 2. Nährstoff-Faktor (Limitiert durch den geringsten Nährstoff)
        # (Gerechte Verteilung ist wichtig, aber wir nehmen den Durchschnitt für Einfachheit)
        avg_nutrients = (self.soil_nutrients_N + self.soil_nutrients_P + self.soil_nutrients_K) / 3.0
        nutrient_factor = avg_nutrients # (0.0 bis 1.0)
        
        # 3. Temperatur-Faktor (Ideal bei 15-25°C)
        temp = self.soil_temperature_celsius
        if temp < 5.0 or temp > 35.0:
            temp_factor = 0.0 # Zu kalt oder zu heiß
        elif temp < 15.0:
            # 5.0 -> 15.0 (0.0 -> 1.0)
            temp_factor = (temp - 5.0) / 10.0
        elif temp > 25.0:
            # 25.0 -> 35.0 (1.0 -> 0.0)
            temp_factor = 1.0 - (temp - 25.0) / 10.0
        else:
            temp_factor = 1.0 # Ideal
            
        temp_factor = self._clamp(temp_factor, 0.0, 1.0)

        # 4. Gesamt-Fruchtbarkeit
        # (Gewichteter Durchschnitt)
        self.soil_fertility_percent = (
            (moisture_factor * 0.4) +  # Feuchtigkeit ist 40%
            (nutrient_factor * 0.4) +  # Nährstoffe sind 40%
            (temp_factor * 0.2)        # Temperatur ist 20%
        ) # Ergibt 0.0 bis 1.0
        
        # 5. Effektive Regenerationsrate
        self.effective_frucht_regeneration_rate = self.base_frucht_regeneration_rate * self.soil_fertility_percent

    def _consume_nutrients(self, fruits_regenerated):
        """Reduziert Nährstoffe basierend auf der Fruchtproduktion."""
        cost_N = self.NUTRIENT_COST_PER_FRUIT['N'] * fruits_regenerated
        cost_P = self.NUTRIENT_COST_PER_FRUIT['P'] * fruits_regenerated
        cost_K = self.NUTRIENT_COST_PER_FRUIT['K'] * fruits_regenerated
        
        self.soil_nutrients_N = max(0.0, self.soil_nutrients_N - cost_N)
        self.soil_nutrients_P = max(0.0, self.soil_nutrients_P - cost_P)
        self.soil_nutrients_K = max(0.0, self.soil_nutrients_K - cost_K)
