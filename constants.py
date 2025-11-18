# DATEI: constants.py
# GEÄNDERTE DATEI: constants.py
"""
Diese Datei enthält alle globalen Balancing-Konstanten für die Simulation.
Dies ermöglicht eine zentrale Verwaltung der Spielbalance.
"""

# --- Ticks ---
UI_UPDATE_INTERVAL_MS = 1 # 100 alter Wert
DEFAULT_LOGIC_TICK_MS = 50  

# --- BALANCING (Nahrung) ---
NAHRUNG_VERBRAUCH_KIND_SEC = 0.01          
NAHRUNG_VERBRAUCH_STAMM_SEC = 0.02         
NAHRUNG_VERBRAUCH_JAEGER_SEC = 0.03        

# Inaktive Sammler 
NAHRUNG_VERBRAUCH_SAMMLER_INAKTIV_SEC = 0.02 

# Aktive Sammler
NAHRUNG_VERBRAUCH_FOOD_SAMMLER_BASIS_SEC = 0.03
NAHRUNG_VERBRAUCH_FOOD_SAMMLER_REISE_SEC = 0.035
NAHRUNG_VERBRAUCH_WOOD_SAMMLER_BASIS_SEC = 0.04
NAHRUNG_VERBRAUCH_WOOD_SAMMLER_REISE_SEC = 0.045
NAHRUNG_VERBRAUCH_STONE_SAMMLER_BASIS_SEC = 0.05
NAHRUNG_VERBRAUCH_STONE_SAMMLER_REISE_SEC = 0.055

# Forscher
NAHRUNG_VERBRAUCH_FORSCHER_UNTATIG_SEC = 0.025 
NAHRUNG_VERBRAUCH_FORSCHER_AKTIV_SEC = 0.035   

# Andere Spielbalance
NAHRUNG_VERDERB_RATE_PROZENT_SEC = 0.001 
NAHRUNG_PASSIV_SAMMELRATE_PRO_SAMMLER_SEC = 0.1 
GEBURTENRATE_PRO_TAG_PRO_ZWEI_ERWACHSENE = 0.005
WACHSTUMSDAUER_KIND_SEC = 60 * 10
HUNGER_TOD_SCHWELLE = 10.0

# --- Gruppen-Parameter Balancing ---
HYGIENE_ABNAHME_PRO_KOPF_SEC = 0.0005 
HYGIENE_ABNAHME_REGEN_MOD = 1.5      
TOXIN_ABBAU_RATE_SEC = 0.01          
ZUSAMMENHALT_VERLUST_TOD = 5.0       
ZUSAMMENHALT_VERLUST_HUNGER = 0.001  
ZUSAMMENHALT_GEWINN_UEBERFLUSS = 0.0005 

# Risiken: Krankheit & Parasiten
KRANKHEIT_RISIKO_HYGIENE_SCHWELLE = 50.0
KRANKHEIT_RISIKO_CHANCE_PRO_SEC = 0.0001
PARASITEN_RISIKO_HYGIENE_SCHWELLE = 20.0
PARASITEN_WACHSTUM_RATE_SEC = 0.005   
PARASITEN_HEILUNG_HYGIENE_SCHWELLE = 80.0
PARASITEN_HEILUNG_RATE_SEC = 0.002    

# Individuelles Verletzungsrisiko
VERLETZUNG_RISIKO_STATUS_MOD = 2.0 
VERLETZUNG_RISIKO_KIND_MIN = 0.005       
VERLETZUNG_RISIKO_FREI_MIN = 0.01        
VERLETZUNG_RISIKO_FORSCHER_PASSIV_MIN = 0.01
VERLETZUNG_RISIKO_SAMMLER_PASSIV_MIN = 0.01 
VERLETZUNG_RISIKO_FORSCHER_AKTIV_MIN = 0.05 
VERLETZUNG_RISIKO_NAHRUNG_AKTIV_MIN = 0.10 
VERLETZUNG_RISIKO_HOLZ_AKTIV_MIN = 0.15    
VERLETZUNG_RISIKO_STEIN_AKTIV_MIN = 0.25   
VERLETZUNG_RISIKO_JAEGER_AKTIV_MIN = 0.40  

# Dauer
KRANKHEIT_DAUER_SEC = 60 * 3  
VERLETZUNG_DAUER_SEC = 60 * 2 

# Nahrungs-Modifikatoren bei Status
PARASITEN_NAHRUNGS_MALUS = 1.50 
KRANKE_NAHRUNGS_VERBRAUCH_SEC = 0.02
VERLETZTE_NAHRUNGS_VERBRAUCH_SEC = 0.02

ERN_NAHRUNGS_PUFFER_TAGE = 3.0 

# --- NEU: Erweitertes Wetter-Balancing (Realismus) ---

# Trägheit (Inertia) - Wie schnell passt sich der IST-Wert dem ZIEL-Wert an?
ENV_CHANGE_RATE_TEMP = 0.08      
ENV_CHANGE_RATE_HUMIDITY = 0.1  
ENV_CHANGE_RATE_WIND = 0.05      
ENV_CHANGE_RATE_PRESSURE = 0.10  

# Diurnaler Druckzyklus
PRESSURE_DIURNAL_AMPLITUDE_HPA = 0.8 # Amplitude des täglichen Sinus
PRESSURE_DIURNAL_FREQUENCY = 4.0 # Zwei Peaks und zwei Täler pro Tag

# Wind & Druck
WIND_GUST_INTENSITY = 12.0       
WIND_NOISE_SPEED = 0.05          
PRECIP_DISPLAY_THRESHOLD_MM = 0.1 

# Temperatur-Jahresverlauf
YEAR_TEMP_MIN = -2.0  
YEAR_TEMP_MAX = 24.0  

# Saisonale Wetter-Konfiguration
SEASONAL_WEATHER_DEFAULTS = {
    # Frühling/Herbst brauchen hohe Varianz für Niederschlagswahrscheinlichkeit
    'SPRING': {'base_pressure': 1013.0, 'variance': 45.0, 'wind_mod': 1.2}, 
    'SUMMER': {'base_pressure': 1018.0, 'variance': 35.0, 'wind_mod': 0.8}, 
    'AUTUMN': {'base_pressure': 1005.0, 'variance': 50.0, 'wind_mod': 1.5}, # Basis leicht gesenkt
    'WINTER': {'base_pressure': 1008.0, 'variance': 55.0, 'wind_mod': 1.3}  # Basis leicht gesenkt
}

# --- UI / Plotting ---
SMOOTHING_INTERVAL_SEC = 300.0
PLOT_LOG_INTERVAL_SEC = 0.3# alt :5.0
PLOT_MAX_HISTORY_SEC = 36000.0
TRIBE_PLOT_MAX_HISTORY_SEC = 36000.0 
WEATHER_PLOT_MAX_HISTORY_SEC = 36000.0 

TRIBE_PLOT_STATUS_KEYS = {
    'Hygiene (%)': 'hygiene',
    'Soz. Zusammenhalt (%)': 'zusammenhalt',
    'Parasitenbefall (%)': 'parasiten',
    'Ernährungsstatus (%)': 'ernaehrung',
    'Verletzungsrisiko (Ø %)': 'verletzung'
}

WEATHER_PLOT_STATUS_KEYS = {
    'Temperatur (°C)': 'temp',
    'Gefühlte Temp (°C)': 'app_temp',
    'Luftdruck (hPa)': 'pressure',
    'Bewölkung (%)': 'clouds',
    'Luftfeuchtigkeit (%)': 'humidity',
    'Wind (km/h)': 'wind',
    'Sonneneinstrahlung (W/m²)': 'solar',
    'Niederschlag (mm/h)': 'precip'
}

TRIBE_PLOT_TIMESPANS = {
    '5 Min': 300,
    '30 Min': 1800,
    '5 Std': 18000,
    '10 Std': 36000
}

# --- Zeit & Karte ---
SECONDS_PER_GAME_DAY = 60 * 5
DAYS_PER_SEASON = 10
MAP_WIDTH = 50
MAP_HEIGHT = 50

SPEED_LEVELS = {
    'pause': (100, 0.0),
    'slow': (100, 0.5),
    'normal': (50, 1.0),
    'fast': (25, 2.0),
    'hyper': (10, 50) # alt 12 ; 4.0
}
SPEED_LEVEL_KEYS = ['pause', 'slow', 'normal', 'fast', 'hyper']

TRIBE_TAB_INFO_TEXTS = {
    'hygiene': "Hygiene sinkt basierend auf der Bevölkerungsgröße und schneller bei Regen.\nNiedrige Hygiene (<50%) erhöht das Krankheitsrisiko.",
    'zusammenhalt': "Sozialer Zusammenhalt beeinflusst Geburtenrate und Forschung.\nEr steigt bei Nahrungsüberschuss und sinkt bei Hunger/Tod.",
    'parasiten': "Parasitenbefall entsteht bei schlechter Hygiene (<20%) und erhöht den Nahrungsverbrauch drastisch.",
    'verletzung': "Individuelles Risiko pro Minute.\nDer Graph zeigt den gewichteten Durchschnitt aller Stammesmitglieder.\nUnten sehen Sie die detaillierten Risiken pro Gruppe.",
    'krankheit': "Krankheitsrisiko hängt primär von der Hygiene ab.",
    'ernaehrung': "Zeigt an, wie lange die aktuellen Vorräte reichen würden (Puffer)."
}

# --- Forschungsbaum Visualisierung ---
RESEARCH_NODE_WIDTH = 140
RESEARCH_NODE_HEIGHT = 60
RESEARCH_GRID_X = 200  
RESEARCH_GRID_Y = 100  
RESEARCH_OFFSET_X = 50 
RESEARCH_OFFSET_Y = 50 
RESEARCH_LINE_COLOR = "#888888"
RESEARCH_LINE_WIDTH = 3

# --- Display Names für Rollen ---
ROLE_DISPLAY_NAMES = {
    'kind': 'Kinder',
    'frei': 'Freie Arbeiter',
    'forscher': 'Forscher (Aktiv)',
    'jaeger': 'Jäger',
    'unassigned_nahrung': 'Sammler (Nahr.)',
    'unassigned_holz': 'Sammler (Holz)',
    'unassigned_stein': 'Sammler (Stein)',
    'unassigned_forscher': 'Forscher (Inaktiv)',
    'active_food': 'Sammler (Nahr.) [Aktiv]',
    'active_wood': 'Sammler (Holz) [Aktiv]',
    'active_stone': 'Sammler (Stein) [Aktiv]'
}

# --- UI Theme ---
THEME = {
    'BG_PRIMARY': '#2E2E2E',
    'BG_SECONDARY': '#3C3C3C',
    'BG_WIDGET': '#4A4A4A',
    'TEXT_PRIMARY': '#E0E0E0',
    'TEXT_SECONDARY': '#B0B0B0',
    'TEXT_HEADER': '#FFFFFF',
    'BTN_BG': '#5A5A5A',
    'BTN_FG': '#FFFFFF',
    'BTN_ACTIVE': '#6A6A6A',
    'BTN_DISABLED_BG': '#4A4A4A',
    'BTN_DISABLED_FG': '#888888',
    'FONT_FAMILY': 'Segoe UI',
    'FONT_NORMAL': ('Segoe UI', 9),
    'FONT_SMALL': ('Segoe UI', 8), 
    'FONT_BOLD': ('Segoe UI', 10, 'bold'),
    'FONT_HEADER': ('Segoe UI', 12, 'bold'),
    'FONT_LOG': ('Consolas', 9),
    'bg_dark': '#3C3C3C',
    'text_light': '#E0E0E0',
    'BTN_BILANZ_ACTIVE_BG': '#6A6A6A',
    'BTN_BILANZ_ACTIVE_FG': '#FFFFFF',
    
    # Forschung
    'RESEARCH_LOCKED': '#222222',
    'RESEARCH_UNLOCKED': '#666666',     
    'RESEARCH_ACTIVE': '#336699',       
    'RESEARCH_COMPLETED': '#336633',    
    'RESEARCH_BORDER_UNLOCKED': '#FF8800',
    'RESEARCH_BORDER_COMPLETED': '#00FF00',
    'RESEARCH_BORDER_ACTIVE': '#00FFFF',
    'RESEARCH_SELECTED': '#FFFFFF'      
}
