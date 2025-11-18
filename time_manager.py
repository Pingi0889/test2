# DATEI: time_manager.py
# GEÄNDERTE DATEI: time_manager.py
import math
import constants as const

class TimeManager:
    """
    Kapselt die Spielzeit-Logik (Astronomisch: Tag, Nacht, Jahreszeit).
    Berechnet eine stetige Temperatur-Kurve ohne saisonale Sprünge.
    """
    
    # --- Tag/Nacht-Definitionen (0.0 - 1.0) ---
    # Zentriert um 12:00 Uhr (0.5)
    DAY_START_PERCENT = 0.14585  # ca. 03:30 Uhr
    DAY_END_PERCENT = 0.85415    # ca. 20:30 Uhr

    def __init__(self, seconds_per_day, days_per_season):
        self.SECONDS_PER_DAY = seconds_per_day
        self.DAYS_PER_SEASON = days_per_season
        self.SECONDS_PER_SEASON = self.SECONDS_PER_DAY * self.DAYS_PER_SEASON
        self.SECONDS_PER_YEAR = self.SECONDS_PER_SEASON * 4

        self.game_time_seconds_total = 0.0

        # Aktuelle Zeitanzeige
        self.current_day_total = 1
        self.current_day_of_season = 1
        self.current_season = 'SPRING' 
        self.current_year = 1
        self.time_of_day = 'DAY' 

        # Astronomische Basiswerte
        self.base_temperature_celsius = 15.0
        self.current_solar_radiation_base = 0.0 

        # Interne Berechnungswerte
        self._day_progress_percent = 0.0 
        self._year_progress_percent = 0.0

        # Max. Sonnenintensität (schwankt auch etwas über das Jahr, hier vereinfacht pro Saison)
        self.SEASON_MAX_SOLAR = {
            'SPRING': 800.0,
            'SUMMER': 1000.0,
            'AUTUMN': 600.0,
            'WINTER': 400.0
        }

    def update(self, game_time_tick_s):
        """
        Aktualisiert die Spielzeit und die astronomischen Basis-Umweltwerte.
        """
        self.game_time_seconds_total += game_time_tick_s

        # 1. Zeit-Berechnungen (Tag, Jahreszeit, Jahr)
        self.current_year = int(self.game_time_seconds_total // self.SECONDS_PER_YEAR) + 1
        second_in_year = self.game_time_seconds_total % self.SECONDS_PER_YEAR
        self._year_progress_percent = second_in_year / self.SECONDS_PER_YEAR

        season_index = int(second_in_year // self.SECONDS_PER_SEASON)
        if season_index == 0:
            self.current_season = 'SPRING'
        elif season_index == 1:
            self.current_season = 'SUMMER'
        elif season_index == 2:
            self.current_season = 'AUTUMN'
        else:
            self.current_season = 'WINTER'

        self.current_day_total = int(self.game_time_seconds_total // self.SECONDS_PER_DAY) + 1
        second_in_season = second_in_year % self.SECONDS_PER_SEASON
        self.current_day_of_season = int(second_in_season // self.SECONDS_PER_DAY) + 1
        
        # 2. Tageszeit-Berechnungen
        second_in_day = self.game_time_seconds_total % self.SECONDS_PER_DAY
        self._day_progress_percent = second_in_day / self.SECONDS_PER_DAY 

        if self.DAY_START_PERCENT <= self._day_progress_percent < self.DAY_END_PERCENT:
            self.time_of_day = 'DAY'
        else:
            self.time_of_day = 'NIGHT'

        # 3. Basis-Umweltwerte berechnen (VÖLLIG NEUE LOGIK OHNE SPRÜNGE)
        
        # A. Jahres-Kurve (Saisonaler Durchschnitt)
        # Wir nutzen -cos(2*pi*t), damit das Minimum (Winter) am Anfang/Ende ist 
        # und das Maximum (Sommer) in der Mitte.
        # Jahr 0.0 = Anfang Frühling (laut Index), aber Winter ist Index 3. 
        # Um Winter als "Tal" und Sommer als "Berg" zu haben, shiften wir die Phase.
        # Wir nehmen an: 0.0=Frühling, 0.25=Sommer, 0.5=Herbst, 0.75=Winter.
        # Wir wollen Max bei 0.25 (Sommer) und Min bei 0.75 (Winter).
        
        year_rad = self._year_progress_percent * 2.0 * math.pi
        # sin(0)=0 (Frühling Mitte), sin(pi/2)=1 (Sommer), sin(pi)=0 (Herbst), sin(3pi/2)=-1 (Winter)
        seasonal_factor = math.sin(year_rad) 
        
        # Interpolation zwischen Min und Max Jahrestemperatur
        avg_temp = const.YEAR_TEMP_MIN + (const.YEAR_TEMP_MAX - const.YEAR_TEMP_MIN) * (seasonal_factor + 1.0) * 0.5
        
        # B. Tages-Kurve (Tag/Nacht Zyklus)
        # Shift: Heißeste Zeit ca. 14:00 Uhr (ca. 0.58 des Tages)
        shifted_day_progress = (self._day_progress_percent - 0.08) % 1.0
        day_rad = shifted_day_progress * 2.0 * math.pi
        day_factor = -math.cos(day_rad) # -1 bei Nacht, +1 am Tag
        
        # Amplitude hängt von der Jahreszeit ab (Sommer heißere Tage, Winter weniger Differenz)
        # Einfache Annäherung: Amplitude ist höher im Sommer
        daily_swing = 5.0 + (5.0 * (seasonal_factor + 1.0) * 0.5) # 5 Grad im Winter, 10 Grad im Sommer (Halb-Amplitude)
        
        self.base_temperature_celsius = avg_temp + (day_factor * daily_swing)

        # C. Sonnenstrahlung (Nur Tagsüber, abhängig von Saison)
        if self.time_of_day == 'DAY':
            day_progress_mapped = (self._day_progress_percent - self.DAY_START_PERCENT) / (self.DAY_END_PERCENT - self.DAY_START_PERCENT)
            solar_cycle_rad = day_progress_mapped * math.pi 
            solar_factor = math.sin(solar_cycle_rad)
            
            max_solar = self.SEASON_MAX_SOLAR.get(self.current_season, 800.0)
            self.current_solar_radiation_base = max_solar * solar_factor
        else:
            self.current_solar_radiation_base = 0.0

    def get_display_strings(self):
        day_str = f"Tag {self.current_day_of_season}"
        season_translations = {
            'SPRING': "Frühling",
            'SUMMER': "Sommer",
            'AUTUMN': "Herbst",
            'WINTER': "Winter"
        }
        season_str = season_translations.get(self.current_season, "Unbekannt")
            
        date_str = f"Jahr {self.current_year}, {season_str} ({day_str})"
        time_of_day_str = "Tag" if self.time_of_day == 'DAY' else "Nacht"
            
        return {
            'date': date_str,
            'time_of_day': time_of_day_str,
        }
