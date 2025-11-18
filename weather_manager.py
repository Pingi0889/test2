# GEÄNDERTE DATEI: weather_manager.py
import random
import math
import constants as const

class WeatherManager:
    """
    Verwaltet das Wettersystem.
    Fokus auf realistische "Wetterlagen" (Druck bleibt mal länger tief/hoch)
    und korrekte gefühlte Temperatur (Hitzeindex + Windchill).
    """

    def __init__(self, time_manager):
        self.time_manager = time_manager 

        # Initialisierung
        defaults = const.SEASONAL_WEATHER_DEFAULTS.get('SPRING', {'base_pressure': 1013.0})
        self.current_pressure_hpa = defaults['base_pressure']
        # pressure_trend_target ist der langfristige Random-Walk-Wert
        self.pressure_trend_target = defaults['base_pressure'] 
        
        # Haupt-Umweltwerte
        self.current_cloud_coverage_percent = 0.0 
        self.current_temperature_celsius = 15.0
        self.current_apparent_temp_celsius = 15.0 
        self.current_humidity_percent = 60.0
        self.current_precipitation_mm_hr = 0.0
        self.current_solar_radiation_w_m2 = 0.0
        self.current_wind_speed_kmh = 5.0
        
        # Anzeige
        self.current_weather_state_display = "Sonnig"

        # Interne Simulation
        self._wind_trend = 0.0
        self._cloud_noise_value = 0.0 
        self._current_gust = 0.0
        
    def _clamp(self, value, min_val, max_val):
        return max(min_val, min(value, max_val))

    def _lerp(self, current, target, rate, dt):
        """Lineare Interpolation für weiche Übergänge."""
        # Schutz gegen Overshooting bei großen dt
        rate = min(rate * 60.0 * dt, 1.0) 
        step = (target - current) * rate
        return current + step

    def update(self, game_time_tick_s):
        self._update_pressure(game_time_tick_s)
        self._update_clouds(game_time_tick_s)
        self._update_weather_values(game_time_tick_s)
        self._update_display_state()

    def _update_pressure(self, tick_s):
        """
        Simuliert Luftdruck mit 
        1. Saisonaler Basis
        2. Random Walk Drift (Wetterfronten)
        3. Diurnaler Zyklus (Täglicher Rhythmus)
        """
        season = self.time_manager.current_season
        defaults = const.SEASONAL_WEATHER_DEFAULTS.get(season, const.SEASONAL_WEATHER_DEFAULTS['SPRING'])
        
        base_pressure = defaults['base_pressure']
        variance = defaults['variance']
        day_progress = self.time_manager._day_progress_percent # 0.0 bis 1.0

        # --- 1. Random Walk Drift (Wetterfronten) ---
        # ERHÖHT: Random Walk auf 0.35, um stärkere Abweichungen vom Base-Druck zu erlauben.
        stochastic_drift_range = 0.35 # Max. +/- 0.35 hPa pro Sekunde (Normal-Geschw.)
        drift = random.uniform(-stochastic_drift_range, stochastic_drift_range) * tick_s
        
        self.pressure_trend_target += drift
        
        # --- 2. Dynamische Rückstellkraft (Mean Reversion) ---
        # EXTREM REDUZIERT: Pull-Faktor auf 0.00005, damit Random Walk länger dominieren kann.
        dist_to_base = base_pressure - self.pressure_trend_target
        
        # Starker Pull-Faktor, um den Trend-Wert langfristig am Base-Wert zu halten.
        # Der Pull wird außerhalb der Varianz noch stärker.
        if abs(dist_to_base) < (variance * 0.5):
            pull_factor = 0.0005 # Sehr, sehr schwache Rückstellkraft im normalen Bereich
        else:
            # Bei Extremwerten noch stärker zurückziehen (Begrenzung des Systems)
            pull_factor = 0.05 
            
        # Mean Reversion wirkt auf den Trend-Wert.
        self.pressure_trend_target += dist_to_base * pull_factor * tick_s 
        
        # --- 3. Diurnaler Zyklus (Täglicher Rhythmus) ---
        # Simuliert die zwei Maxima (~10h, ~22h) und zwei Minima (~4h, ~16h)
        shifted_progress = (day_progress + 0.16) % 1.0 
        diurnal_rad = shifted_progress * const.PRESSURE_DIURNAL_FREQUENCY * math.pi
        
        diurnal_cycle = math.cos(diurnal_rad) * const.PRESSURE_DIURNAL_AMPLITUDE_HPA
        
        # Gesamter Trend ist Random Walk + Mean Reversion + Diurnal Cycle
        final_trend_target = self.pressure_trend_target + diurnal_cycle

        # 4. Limits
        min_p = 960.0 
        max_p = 1060.0
        final_trend_target = self._clamp(final_trend_target, min_p, max_p)

        # 5. Trägheit 
        diff = final_trend_target - self.current_pressure_hpa
        change = diff * const.ENV_CHANGE_RATE_PRESSURE * tick_s
        self.current_pressure_hpa += change

    def _update_clouds(self, tick_s):
        """
        Mapping Druck -> Wolken.
        Hoher Druck = Wenig Wolken.
        Tiefer Druck = Viele Wolken.
        """
        # Schwellenwerte anpassen für realistischeres Verhalten
        high_pressure = 1022.0
        low_pressure = 1005.0 
        
        # Basis-Berechnung
        if self.current_pressure_hpa >= high_pressure:
            cloud_target = 0.0
        elif self.current_pressure_hpa <= low_pressure:
            cloud_target = 1.0
        else:
            # Linear dazwischen mappen
            ratio = (self.current_pressure_hpa - low_pressure) / (high_pressure - low_pressure)
            cloud_target = 1.0 - ratio
        
        # Rauschen hinzufügen (Wolken sind nie statisch)
        # Stärkeres Rauschen, um 50% Stagnation zu vermeiden
        noise_change = random.uniform(-0.15, 0.15) * tick_s
        self._cloud_noise_value += noise_change
        self._cloud_noise_value = self._clamp(self._cloud_noise_value, -0.2, 0.2)
        
        # Soft Reversion des Rauschens zu 0
        self._cloud_noise_value *= (1.0 - (0.05 * tick_s))
        
        final_cloud_target = cloud_target + self._cloud_noise_value
        
        # Langsame Anpassung der tatsächlichen Bewölkung
        self.current_cloud_coverage_percent = self._lerp(
            self.current_cloud_coverage_percent, 
            self._clamp(final_cloud_target, 0.0, 1.0),
            0.05, # Cloud change rate
            tick_s
        )

    def _update_weather_values(self, tick_s):
        base_temp = self.time_manager.base_temperature_celsius
        base_solar = self.time_manager.current_solar_radiation_base
        time_of_day = self.time_manager.time_of_day
        clouds = self.current_cloud_coverage_percent
        
        season = self.time_manager.current_season
        defaults = const.SEASONAL_WEATHER_DEFAULTS.get(season, const.SEASONAL_WEATHER_DEFAULTS['SPRING'])
        wind_mod = defaults.get('wind_mod', 1.0)

        # --- 1. TEMPERATUR ---
        cloud_temp_mod = 0.0
        if time_of_day == 'DAY':
            cloud_temp_mod = -10.0 * clouds * (base_solar / 1000.0) 
        else:
            cloud_temp_mod = 5.0 * clouds 
            
        target_temp = base_temp + cloud_temp_mod
        
        self.current_temperature_celsius = self._lerp(
            self.current_temperature_celsius, target_temp, const.ENV_CHANGE_RATE_TEMP, tick_s
        )

        # --- 2. WIND (Organischer Random Walk) ---
        pressure_delta = abs(1013.0 - self.current_pressure_hpa)
        base_wind_target = (3.0 + (pressure_delta * 2.0)) * wind_mod
        
        # Random Walk für Wind-Rauschen
        self._wind_trend += random.uniform(-1.0, 1.0) * tick_s
        self._wind_trend = self._clamp(self._wind_trend, -5.0, 5.0) 
        self._wind_trend *= (1.0 - (0.1 * tick_s))

        # Böen 
        if random.random() < (0.005 * tick_s): 
            self._current_gust = const.WIND_GUST_INTENSITY + (pressure_delta * 0.8)
            
        self._current_gust = self._lerp(self._current_gust, 0.0, 0.5, tick_s) 

        target_wind = base_wind_target + self._wind_trend + self._current_gust
        target_wind = max(0.0, target_wind)

        self.current_wind_speed_kmh = self._lerp(
            self.current_wind_speed_kmh, target_wind, const.ENV_CHANGE_RATE_WIND, tick_s
        )

        # --- 3. NIEDERSCHLAG ---
        rain_probability_clouds = 0.0
        if clouds > 0.7:
            rain_probability_clouds = (clouds - 0.7) / 0.3 
            
        rain_probability_pressure = 0.0
        if self.current_pressure_hpa < 1008.0:
            rain_probability_pressure = (1008.0 - self.current_pressure_hpa) / 20.0
            rain_probability_pressure = self._clamp(rain_probability_pressure, 0.0, 1.0)
            
        precip_target = 0.0
        if rain_probability_clouds > 0 and rain_probability_pressure > 0:
            base_intensity = rain_probability_clouds * rain_probability_pressure
            precip_target = base_intensity * 20.0 
            
            if random.random() < 0.3:
                precip_target *= 1.5
            
        self.current_precipitation_mm_hr = self._lerp(
            self.current_precipitation_mm_hr, precip_target, 0.2, tick_s
        )
        if self.current_precipitation_mm_hr < 0.05: self.current_precipitation_mm_hr = 0.0
        
        # --- 4. LUFTFEUCHTIGKEIT ---
        base_humidity = 80.0 - (self.current_temperature_celsius * 1.2)
        cloud_humid_mod = clouds * 15.0
        target_humidity = base_humidity + cloud_humid_mod
        
        if self.current_precipitation_mm_hr > 0.1:
            target_humidity = 98.0 
            
        target_humidity = self._clamp(target_humidity, 15.0, 100.0)
        self.current_humidity_percent = self._lerp(
            self.current_humidity_percent, target_humidity, const.ENV_CHANGE_RATE_HUMIDITY, tick_s
        )

        # --- 5. SOLAR ---
        solar_factor = 1.0 - (clouds * 0.95) 
        target_solar = base_solar * solar_factor
        self.current_solar_radiation_w_m2 = self._lerp(
            self.current_solar_radiation_w_m2, target_solar, 0.2, tick_s
        )
        
        # --- 6. GEFÜHLTE TEMP ---
        self._calculate_apparent_temp()

    def _calculate_apparent_temp(self):
        """
        Berechnet realistische gefühlte Temperatur (Windchill vs Heat Index).
        """
        T = self.current_temperature_celsius
        V_kmh = self.current_wind_speed_kmh
        RH = self.current_humidity_percent
        
        apparent = T

        # 1. WINDCHILL (relevant bei T <= 10°C und Wind > 5 km/h)
        if T <= 10.0 and V_kmh >= 5.0:
            apparent = 13.12 + (0.6215 * T) - (11.37 * (V_kmh**0.16)) + (0.3965 * T * (V_kmh**0.16))
            if apparent > T: apparent = T

        # 2. HEAT INDEX (relevant bei T >= 21°C)
        elif T >= 21.0:
            if RH > 40.0:
                extra_humidity = RH - 40.0
                temp_factor = (T - 21.0) * 0.05 
                heat_add = extra_humidity * 0.1 * (1.0 + temp_factor)
                apparent = T + heat_add
            else:
                # Trockene Hitze (kühler durch Verdunstung)
                missing_humidity = 40.0 - RH
                heat_sub = missing_humidity * 0.05
                apparent = T - heat_sub
                
        self.current_apparent_temp_celsius = apparent

    def _update_display_state(self):
        precip = self.current_precipitation_mm_hr
        clouds = self.current_cloud_coverage_percent
        temp = self.current_temperature_celsius
        is_snow = temp < 0.0

        if precip > 5.0:
            self.current_weather_state_display = "Schneesturm" if is_snow else "Sturm/Starkregen"
        elif precip > 1.5:
             self.current_weather_state_display = "Schneefall" if is_snow else "Regen"
        elif precip > const.PRECIP_DISPLAY_THRESHOLD_MM:
             self.current_weather_state_display = "Leichter Schnee" if is_snow else "Nieselregen"
        elif clouds > 0.8:
            self.current_weather_state_display = "Bedeckt"
        elif clouds > 0.4:
            self.current_weather_state_display = "Bewölkt"
        elif clouds > 0.15:
            self.current_weather_state_display = "Heiter"
        else:
            self.current_weather_state_display = "Sonnig/Klar"

    def get_display_strings(self):
        display_str = self.current_weather_state_display
        
        if self.current_precipitation_mm_hr > const.PRECIP_DISPLAY_THRESHOLD_MM:
            display_str += f" ({self.current_precipitation_mm_hr:.1f} mm/h)"
        
        # Trend-Pfeil
        pressure_icon = "→"
        diff = self.pressure_trend_target - self.current_pressure_hpa
        if diff > 0.5: pressure_icon = "↗"
        elif diff < -0.5: pressure_icon = "↘"

        return {
            'state': display_str,
            'temperature': f"{self.current_temperature_celsius:.1f}°C",
            'apparent_temp': f"Gefühlt: {self.current_apparent_temp_celsius:.1f}°C",
            'humidity': f"{self.current_humidity_percent:.0f}%",
            'wind': f"{self.current_wind_speed_kmh:.1f} km/h",
            'solar': f"{self.current_solar_radiation_w_m2:.0f} W/m²",
            'pressure': f"{self.current_pressure_hpa:.0f} hPa {pressure_icon}",
            'clouds': f"{int(self.current_cloud_coverage_percent * 100)}%"
        }
