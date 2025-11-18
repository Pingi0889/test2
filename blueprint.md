# DATEI: blueprint.md
# STATUS: REALISTISCHES WETTER (Organischer Wind & Diurnaler Druck)

Projekt-Blaupause: Steinzeit Management

0. Workflow-Anleitung (Version 3.0 - Modular)

    **Kern-Dateien:**
    1.  `blueprint.md` (Diese Datei): Enthält die Kernstruktur (Dateien, Klassen, Attribute) und den Workflow. Muss *immer* in Schritt 1 und 3 bereitgestellt werden.
    2.  `flows.md` (Separate Datei): Enthält die detaillierten Interaktions-Flows. Muss *nur auf explizite Anforderung* in Schritt 2 mitgeliefert werden.

    Ziel: Definiert einen iterativen Workflow, um Code-Integrität und Modularisierung zu wahren.

    Schritt 1 (USER): User stellt ein Ziel (z.B. "Füge Hütte hinzu") und diese BLUEPRINT.md bereit.

    Schritt 2 (GEMINI): Gemini analysiert das Ziel und gibt eine reine Text-Antwort aus, die *ausschließlich* die initial benötigten Dateien anfordert (z.B. Codedateien).
        **REGEL (Flows):** Falls das Ziel komplexe Interaktionen berührt, fordert Gemini hier *explizit* auch die `flows.md` an.
        **WICHTIGE REGEL (GEMINI):** Die Blueprint.md wird in diesem Schritt **NICHT** ausgegeben. Die Antwort ist *nur* die Dateianforderung.
        **NEUE REGEL (Strikte Anforderung):** Gemini darf in Schritt 4 **nur** die Codedateien ausgeben, die in diesem Schritt (oder einer Nachforderung in Fall B) explizit angefordert *und* vom User in Schritt 3 bereitgestellt wurden.

    Schritt 3 (USER): User stellt diese BLUEPRINT.md und den Code der in Schritt 2 angeforderten Dateien (sowie ggf. die `flows.md`) bereit.

        **--- NEUE REGEL (USER) ---**
        **WICHTIGE REGEL (USER):** Bei der nächsten Anfrage (Schritt 1 oder 3) *muss* der User die **gesamte, von Gemini in Schritt 4A zuletzt bereitgestellte Blaupause** verwenden. Das Hochladen einer veralteten Blaupause führt zu Synchronisationsfehlern und Informationsverlust.
        **--- ENDE NEUE REGEL ---**

    Schritt 4 (GEMINI - Bearbeitung): Gemini beginnt mit der Implementierung.
        **REGEL (Modularisierung):** Bei der Implementierung ist darauf zu achten, dass Code refaktorisiert und in neue Dateien aufgeteilt wird, falls eine einzelne Datei droht, die Grenze von 1000 Zeilen zu überschreiten.
        **NEUE REGEL (Code-Integrität):** Beim Ändern einer Datei muss Gemini den *gesamten* Code, der *nicht* vom aktuellen Ziel betroffen ist (z.B. bestehende Funktionen, Klassen, Kommentare, Importe), exakt 1:1 beibehalten. Es darf kein Code unbeabsichtigt verloren gehen oder geändert werden.

        Fall A (Erfolg / Modularisierung): Das Ziel wird vollständig umgesetzt.
            1. Gemini aktualisiert Sektion 1 (Projekt-Dateien), Sektion 2 (Klassen) und Sektion 3 (Attribute) in dieser Blueprint (intern).
                **NEUE "DELTA-REGEL" (GEMINI):** Beim Verfassen der finalen Blaupause (Schritt 4A.2) ist der Prozess für Sektion 2 (Klassen) wie folgt:
                1.  **Vorlage:** Nimm Sektion 2 aus der vom User in Schritt 3 bereitgestellten Blaupause als *exakte Vorlage*.
                2.  **Delta (Änderung):** Modifiziere *ausschließlich* die Beschreibungen der Klassen, die in diesem Task (Schritt 4A) aktiv geändert wurden (Fokus auf *Verantwortlichkeiten*).
                3.  **Kopie (Beibehaltung):** Die Beschreibungen *aller other Klassen* müssen 1:1 und vollständig aus der Vorlage (Schritt 3) kopiert werden.
                4.  **Verbot:** Ein `(Unverändert)`-Tag oder das Weglassen einer Klasse in Sektion 2 ist **strikt verboten**.
            
            **--- NEUE AUSGABEREIHENFOLGE (GEMINI) - INTERAKTIV (GEÄNDERT) ---**
            2. Gemini liefert die **erste geänderte oder neue Codedatei** (inklusive Dateiname).
            3. Gemini gibt die Anzahl der verbleibenden Dateien an (z.B. "Es folgen noch X weitere Dateien.") und **wartet**.
            4. Der User *muss* mit dem einzelnen Befehl "**weiter**" antworten.
            5. Gemini liefert (erst *nach* Empfang von "weiter") die **nächste geänderte oder neue Codedatei**. (Die Schritte 3, 4 und 5 werden wiederholt, bis alle Codedateien geliefert wurden.)
            6. Nach der letzten Codedatei gibt Gemini eine explizite Anweisung, falls Dateien **gelöscht** werden müssen.
            7. **Falls `flows.md` angefordert wurde UND sich geändert hat,** gibt Gemini (danach) die aktualisierte `flows.md` aus.
            8. **Gemini gibt (als Letztes) die gesamte, aktualisierte BLUEPRINT.md in einem Code-Block aus.**
            (-> Workflow-Ende für diesen Task)

        Fall B (Nachforderung): Gemini stellt fest, dass weitere, initial nicht angeforderte Dateien zur Umsetzung benötigt werden (inkl. `flows.md`, falls vergessen).
            1. Gemini stoppt die Implementierung und liefert keinen Code.
            2. Gemini listet die zusätzlich benötigten Dateien auf.

    Schritt 5 (USER - Nachlieferung): User sieht die Nachforderung (Fall B) und stellt die zusätzlichen Dateien (und die BLUEPRINT.md aus Schritt 3) bereit. -> Workflow geht weiter bei Schritt 4.

1. Projekt-Dateien

    **# NEUE KERN-DATEIEN**
    constants.py
    main.py
    tribe_manager.py
    stats_manager.py
    
    **# UI-DATEIEN**
    ui_manager.py
    ui_overview_tab.py
    ui_building_tab.py
    ui_balance_tab.py
    ui_tribe_tab.py
    ui_research_tab.py
    ui_weather_tab.py 
    ui_status_bar.py 
    
    **# KARTEN-DATEIEN**
    map_manager.py
    map_window.py
    worker_group.py
    tile.py
    
    **# FORSCHUNGS-DATEIEN**
    research_manager.py
    event_window.py
    
    **# HANDLER-DATEIEN**
    action_handler.py
    map_interaction_handler.py
    research_handler.py
    building_handler.py
    
    **# GEBÄUDE & PLOTTING**
    building_manager.py
    plot_manager.py
    
    **# UMWELT-DATEIEN**
    time_manager.py
    weather_manager.py

2. Klassen & Verantwortlichkeiten

Constants (in constants.py) (GEÄNDERT)

    Zweck: Definiert alle globalen Balancing-Konstanten.
    
    Verantwortung:
    
        Definiert Tick-Raten (`UI_UPDATE_INTERVAL_MS`).
        Definiert Balancing-Werte (Nahrungsverbrauch, Gruppen-Parameter, Risiken, Heilungsdauer).
        Definiert eine gestaffelte Hierarchie für Nahrungsverbrauch.
        Definiert Verletzungsrisiken basierend auf Rolle und Status.
        Definiert `ROLE_DISPLAY_NAMES` für die benutzerfreundliche Anzeige von Rollen im UI.
        **Definiert Wetter-Balancing (Erhöhte Varianz, schnellere Druck-Anpassung, Random-Walk Parameter für Wind).**
        **Definiert Konstanten für den Diurnalen Druckzyklus (Amplitude, Frequenz).**
        Definiert `YEAR_TEMP_MIN` und `YEAR_TEMP_MAX` für die stetige Jahres-Temperaturkurve.
        Definiert UI-Konstanten (Plotting-Intervalle, `SMOOTHING_INTERVAL_SEC`).
        Definiert Plot-Konstanten für Stamm- und Wetter-Tabs.
        Definiert visuelle Konstanten für den Forschungsbaum (`RESEARCH_NODE_WIDTH`, `RESEARCH_LINE_COLOR`, `RESEARCH_GRID_...`).
        Definiert spezifische Farbcodes für Forschungs-Status (`RESEARCH_LOCKED`, `RESEARCH_UNLOCKED`, etc.) im `THEME`-Wörterbuch.

StoneAgeIdle (in main.py)

    Zweck: Hauptklasse (Spielzustand und Orchestrierung der Manager/Loops).
    
    Verantwortung:
    
        Hält den Kern-Spielzustand (Ressourcen: `nahrung`, `aeste`...; Bevölkerung: `stammesmitglieder_frei`, `kinder_total`...; Rollen: `unassigned_nahrungssammler`...).
        Hält das Sichtbarkeits-Flag für Jäger (`jaeger_unlocked`).
        Hält die Zustände der Gruppen-Parameter (`hygiene_percent`, `kranke_mitglieder`, `kranke_liste`...).
        Hält den Auswahl-Zustand (`selection_mode`, `selection_amount`) und den Spiel-Status (`game_over`, `current_speed_level`).
        Importiert das `theme` aus `constants.py`.
        Initialisiert *alle* Manager (Map, Research, Building, Time, Weather, UI, **Tribe**, **Stats**) und alle Handler (Action, Map, Research, Building).
        Injiziert Abhängigkeiten (z.B. `ui_manager` in Handler, `game` und `ui_manager` in `TribeManager`).
        Definiert den `game_loop` (Logik): Orchestriert die Updates der Logik-Manager (Time, Weather, Map-Tiles, WorkerGroups, Research, **TribeManager**).
        Definiert den `ui_update_loop` (UI): Orchestriert die Updates der UI-Manager (**StatsManager** für Datenaggregation, `ui_manager` für GUI-Updates).
        Ruft im `ui_update_loop` `stats_manager.trigger_tribe_plot_update()` auf.
        Ruft im `ui_update_loop` `stats_manager.trigger_weather_plot_update()` auf (für den neuen Tab).
        Implementiert die Callbacks, die von anderen Objekten aufgerufen werden (z.B. `on_resource_delivered`, `_trigger_game_over`).
        Stellt zentrale Helfer-Methoden bereit, die den globalen Spielzustand abfragen oder ändern (z.B. `get_total_stammesmitglieder_gesamt`, `kann_kaufen`, `bezahle_kosten`).
        Stellt `get_tile_assignments()` bereit (für Karten-Highlights).
        Stellt `get_role_status_breakdown(role_type)` bereit: Berechnet dynamisch die Aufschlüsselung (Total, Frei, Aktiv, S/V) für eine Rolle.

TribeManager (in tribe_manager.py)

    Zweck: Kapselt die gesamte Logik für Bevölkerung, Gesundheit und Unterhalt.
    
    Verantwortung:
    
        Hält Referenzen auf `game` (für Daten) und `ui_manager` (für Logging).
        Importiert Konstanten aus `constants.py`.
        `update_gruppen_parameter`: Berechnet Hygiene, Toxin, Zusammenhalt, Parasiten (%).
        `update_gruppen_parameter`: Berechnet das gewichtete durchschnittliche Verletzungsrisiko aller Stammesmitglieder für die Statistik (`game.verletzungsrisiko_percent`) und das UI.
        `update_gruppen_parameter`: Erstellt eine detaillierte Liste (`breakdown_list`) aller Gruppen und ihrer spezifischen Risiken für die UI-Anzeige.
        `update_gruppen_parameter`: Erstellt zusätzlich eine Liste mit Gründen für Status-Modifikatoren (`mod_reasons`), falls diese aktiv sind (z.B. Ernährung).
        `update_gruppen_parameter`: Iteriert gleichzeitig durch alle Bevölkerungsgruppen, um Verletzungen statistisch auszulösen.
        `_calculate_injuries` / `_check_injury_risk`: Hilfsmethoden zur statistischen Berechnung von Verletzungen in einer Gruppe.
        `update_gruppen_parameter`: Schreibt alle Zwischenwerte (inkl. `verletzung_risk_breakdown`) in das `game.stats_manager.group_stats`-Wörterbuch.
        `update_recovery`: Verarbeitet die Heilungs-Timer in `game.kranke_liste` und `game.verletzte_liste`.
        `update_hunger_status`: Berechnet den gesamten Nahrungsverbrauch (inkl. Kranke, Verletzte, Parasiten-Malus), berechnet `game.ernaehrung_percent`, reduziert `game.nahrung` und prüft auf Tod (`_toete_zufaelliges_mitglied`).
        `update_hunger_status`: Schreibt die detaillierten Verbrauchs-Werte (z.B. `v_forscher_aktiv_sec`) in das `game.stats_manager.nahrung_verbrauch_stats`-Wörterbuch.
        `update_passives_sammeln`: Berechnet die passive Nahrungsproduktion im Lager.
        `update_geburten`: Berechnet Geburten (skaliert mit Zusammenhalt).
        `update_kinder`: Verarbeitet das Erwachsenwerden von Kindern.
        `_toete_zufaelliges_mitglied`: Implementiert die Logik zur Auswahl von Opfern (priorisiert Kranke/Verletzte) und senkt den Zusammenhalt.

StatsManager (in stats_manager.py)

    Zweck: Kapselt die Logik für Statistik-Aggregation und Plot-Vorbereitung.
    
    Verantwortung:
    
        Hält Referenzen auf `game`, `ui_manager` und `time_manager`.
        Hält die Datenstrukturen für Statistiken (`nahrung_verbrauch_stats`, `resource_history`, `gefilterte_raten_sec`, `long_term_resource_history`).
        Hält die Datenstruktur für den Stamm-Plot (`group_stats_history`), initialisiert basierend auf `constants.TRIBE_PLOT_STATUS_KEYS`.
        Hält die Datenstruktur für den Wetter-Plot (`weather_history`), initialisiert basierend auf `constants.WEATHER_PLOT_STATUS_KEYS`.
        Initialisiert das `group_stats`-Wörterbuch für den "Stamm"-Tab (inkl. `verletzung_risk_breakdown` und `verletzung_risk_mod_reasons`).
        `update_gefilterten_raten`: (Aufgerufen von `ui_update_loop`) Berechnet die geglätteten Raten für das Bilanz-Tab.
        `log_plot_data`: (Aufgerufen von `ui_update_loop`) Speichert Datenpunkte für alle Plots (Ressourcen, Stamm-Status und Wetter). Loggt jetzt auch Luftdruck, Bewölkung (%) und gefühlte Temperatur.
        `trigger_plot_update`: (Aufgerufen von `ui_update_loop`) Holt die aktiven UI-Einstellungen, filtert die Verlaufsdaten, berechnet die Plot-Koordinaten (absolute Minuten) und leitet sie an den `ui_manager` (-> `BalanceTab` -> `PlotManager`).
        `trigger_tribe_plot_update`: (Aufgerufen von `ui_update_loop` oder `TribeTab`) Holt die UI-Einstellungen vom `TribeTab`, filtert `group_stats_history` und leitet die Daten an den `ui_manager` (-> `TribeTab` -> `PlotManager`).
        `trigger_weather_plot_update`: (Aufgerufen von `ui_update_loop` oder `WeatherTab`) Holt die UI-Einstellungen vom `WeatherTab`, filtert `weather_history` und leitet die Daten an den `ui_manager` (-> `WeatherTab` -> `PlotManager`).

UIManager (in ui_manager.py)

    Zweck: Kapselt die gesamte `tkinter` GUI-Erstellung und -Aktualisierung.
    
    Verantwortung:
    
        Hält eine Referenz auf die `game`-Instanz (für Datenzugriff) und die `handlers`.
        Initialisiert die sechs Tab-Klassen: `OverviewTab`, `BuildingTab`, `ResearchTab`, `TribeTab`, `BalanceTab` und `WeatherTab`.
        Übergibt dedizierte `PlotManager`-Instanzen an `TribeTab`, `BalanceTab` und `WeatherTab`.
        Initialisiert `StatusBar` (oben).
        Verwaltet die `map_window_instance` und das modale `game_over_window`.
        `create_widgets`: Baut das Haupt-Layout (Statusleiste, Notebook, Log).
        `update_labels`: Delegiert die Updates an alle Tabs und die Statusleiste.
        `add_to_log`: Verwaltet das Log-Textfeld.
        Verwaltet den Lebenszyklus von `MapWindow` und `EventWindow`.
        Zeigt ein modales Game-Over-Fenster an.
        `trigger_plot_update` / `trigger_tribe_plot_update` / `trigger_weather_plot_update`: Leitet Daten an den entsprechenden Tab weiter.

OverviewTab (in ui_overview_tab.py)

    Zweck: Verwaltet alle Widgets und Updates für den "Übersicht"-Tab.
    
    Verantwortung:
    
        Wird vom `UIManager` initialisiert und erhält `game`, `handlers` und `theme`.
        Hält alle Widgets und `tk.StringVar`s für diesen Tab (Ressourcen, Bevölkerung, Zuweisungen, Zeit, Geschwindigkeit).
        `create_widgets(parent_frame)`: Erstellt alle Widgets.
        `update()`: Aktualisiert alle Labels und Button-Zustände.
        `update()`: Prüft `game.jaeger_unlocked`. Falls True, werden die Jäger-Widgets angezeigt, sonst versteckt.
        `_update_speed_controls()`: Verwaltet Slider/Pause-Button Status.

BuildingTab (in ui_building_tab.py)

    Zweck: Verwaltet alle Widgets und Updates für den "Lager"-Tab.
    
    Verantwortung:
    
        Wird vom `UIManager` initialisiert und erhält `game`, `handlers` und `theme`.
        Hält Widget-Referenzen (`building_widgets`) und Bild-Referenzen (`building_images`).
        `create_widgets(parent_frame)`: Erstellt den scrollbaren Canvas-Bereich für die Gebäude.
        `_create_building_widgets()`: Lädt Bilder (via `Pillow`, falls vorhanden) und erstellt die "Karten" für jedes Gebäude. Bindet Buttons an `handlers['building']`.
        `update()`: Aktualisiert alle Gebäude-Karten (Level, Kosten, Button-Zustände) basierend auf `BuildingManager`-Daten und `game`-Zustand.

ResearchTab (in ui_research_tab.py)

    Zweck: Verwaltet alle Widgets und Updates für den "Forschung"-Tab.
    
    Verantwortung:
    
        Wird vom `UIManager` initialisiert.
        `create_widgets()`: Erstellt ein PanedWindow (Oben/Links: Canvas für Tech-Tree, Unten/Rechts: Detail-Ansicht).
        `update()`: Ruft `_draw_tech_tree` auf und aktualisiert die Details.
        `_draw_tech_tree()`: Zeichnet den Technologiebaum dynamisch auf ein `tk.Canvas`.
        `_draw_node()`: Zeichnet Nodes als Rechtecke an definierten Raster-Koordinaten. Zeigt nur UNLOCKED/COMPLETING/COMPLETED Nodes an.
        `_draw_curved_connection()`: Zeichnet weiche Bezier-Verbindungslinien zwischen Nodes und Voraussetzungen.
        `refresh_details()`: Zeigt Kosten, Dauer, Voraussetzungen und Buttons für die per Klick ausgewählte Forschung an.
        Aktiviert/Deaktiviert den "Start"-Button basierend auf Ressourcen/Arbeitern/Voraussetzungen.
        Bindet den "Start"-Button an `handlers['research'].on_start_research`.

BalanceTab (in ui_balance_tab.py)

    Zweck: Verwaltet alle Widgets und Updates für den "Bilanz"-Tab.
    
    Verantwortung:
    
        Wird vom `UIManager` initialisiert und erhält `game`, `theme` und die `plot_manager`-Instanz.
        Hält GUI-Statusvariablen (z.z. `active_balance_tab`, `active_plot_timespan_sec`).
        `create_widgets(parent_frame)`: Erstellt die Raten-Detail-Frames, die Umschalt-Buttons (Nahrung, Äste etc.) und die Plot-Zeitraum-Buttons.
        `_create_nahrung_details`: Erstellt die Labels für die detaillierte Nahrungsbilanz, inklusive `verb_forscher_untatig_label` und `verb_forscher_aktiv_label`.
        `_create_nahrung_details`: Erstellt das Jäger-Verbrauch-Label (`verb_jaeger_label`), aber `update()` steuert dessen Sichtbarkeit.
        Ruft `plot_manager.embed_plot()` auf, um das Diagramm einzubetten.
        `update()`: Holt Raten pro Sekunde vom `game.stats_manager.nahrung_verbrauch_stats` (z.B. `stats.get('forscher_untatig', 0)`) und die geglätteten Raten vom `game.stats_manager.gefilterte_raten_sec`.
        `update()`: Multipliziert die Raten mit 60 und zeigt sie als ".../min" in den detaillierten Labels.
        `update()`: Prüft `game.jaeger_unlocked`. Wenn True, wird die Jäger-Zeile angezeigt, sonst versteckt.
        `trigger_plot_update()`: Wird vom `UIManager` aufgerufen; leitet alle Daten (inkl. `current_game_time_sec`) an den `plot_manager.update_plot` weiter.
        `_switch_balance_view` / `_set_plot_timespan`: Rufen `self.game.stats_manager.trigger_plot_update()` auf, um den Plot bei Ansichtswechsel zu aktualisieren.

TribeTab (in ui_tribe_tab.py)

    Zweck: Verwaltet alle Widgets und Updates für den "Stamm"-Tab (Gruppenzustände).
    
    Verantwortung:
    
        Wird vom `UIManager` initialisiert und erhält `game`, `theme` und die `plot_manager`-Instanz.
        Implementiert eine `Tooltip`-Helferklasse.
        Hält den UI-Status (`active_status_key`, `active_plot_timespan_sec`).
        `create_widgets()`: Erstellt das Layout (Links: Dropdown/Details, Rechts: Plot).
        `create_widgets()`: Erstellt das `ttk.Combobox` (Dropdown) und bindet `_on_status_selected`.
        `_create_all_detail_frames()`: Erstellt die Detail-Frames für jeden Statuswert (Hygiene, Parasiten etc.) und **Verletzungsrisiko (Container für dynamische Liste).**
        `update()`: Aktualisiert die Detail-Labels basierend auf `game.stats_manager.group_stats`.
        `update()`: Generiert für das Verletzungsrisiko dynamisch eine sortierte Liste aller Gruppen-Risiken.
        `update()`: Implementiert einen Caching-Mechanismus (`_breakdown_widgets_cache`), um Flackern bei der Aktualisierung der dynamischen Liste zu verhindern.
        `update()`: Zeigt die Liste der Modifikator-Gründe (z.B. "Ernährung < 30%") an.
        `_on_status_selected()`: Wechselt den Detail-Frame und den Info-Text.
        `trigger_plot_update()`: Leitet die Daten an den `plot_manager.update_plot`. Erlaubt für 'Verletzung' ein dynamisches Y-Limit.

WeatherTab (in ui_weather_tab.py)

    Zweck: Verwaltet alle Widgets und Updates für den "Wetter"-Tab.
    
    Verantwortung:
    
        Wird vom `UIManager` initialisiert und erhält `game`, `theme` und eine eigene `plot_manager`-Instanz.
        Hält den UI-Status (`active_status_key`, `active_plot_timespan_sec`).
        `create_widgets()`: Erstellt das Layout (Links: Dropdown & Aktuelle Werte, Rechts: Plot).
        `create_widgets()`: Erstellt Dropdown für Wetterparameter (**jetzt inkl. Luftdruck, gefühlte Temp, etc.**).
        `update()`: Aktualisiert die Text-Labels (Info-Box) mit Echtzeit-Daten vom `WeatherManager`. **Zeigt Luftdruck und Trendpfeil an.**
        `trigger_weather_plot_update()`: Leitet Daten an `plot_manager.update_plot` weiter. Übergibt `'auto'` als Limit für Druck, um dynamischen Zoom zu aktivieren.
        `_on_status_selected()`: Trigger sofortiges Update.

StatusBar (in ui_status_bar.py)

    Zweck: Verwaltet alle Widgets und Updates für die Statusleiste (oben).
    
    Verantwortung:
    
        Wird vom `UIManager` (in `create_widgets`) initialisiert.
        `create_widgets()`: Erstellt Widgets für Wetter (Links) und Stamm-Status (Rechts).
        `create_widgets()`: Erstellt Labels für Hygiene, Zusammenhalt, Ernährung, Toxin, Parasiten und Verletzungsrisiko.
        `create_widgets()`: Fügt das Luftdruck-Label (`pressure_label`) hinzu.
        `update()`: Aktualisiert alle Anzeigen in der Leiste basierend auf `game`-Daten.
        `update()`: Passt die Warn-Schwellenwerte für das Verletzungsrisiko an.
        Weist dynamische Farb-Styles (Good, Warn, Bad) zu.

MapManager (in map_manager.py)

    Zweck: Verwaltung der Spielkarte (Grid) und der Tile-Objekte.
    
    Verantwortung:
    
        Generiert die Karte (`_generate_map`, `_run_drunkards_walk`) unter Verwendung von `Tile`-Objekten.
        Speichert Kachel-Typen und angepasste Balancing-Werte (z.B. `DEFAULT_WALD_BRANCH_RATE = 0.02`).
        Definiert Standard-Bodenzustände (Temperatur, Feuchtigkeit, Nährstoffe), die bei der Kachel-Generierung (z.B. in `run_drunkards_walk`) verwendet werden.
        Stellt Kachel-Daten (`get_tile_data`) bereit.
        Implementiert die Pfadfindungs-Logik (`find_path`) mittels BFS für 8 Richtungen (inkl. Diagonalen).

MapWindow (in map_window.py)

    Zweck: Visuelle Darstellung der Karte in einem Tkinter Toplevel-Fenster.
    
    Verantwortung:
    
        Initialisiert das Canvas (definiert `TILE_SIZE` und `COLORS`).
        Zeicht das Terrain (`draw_map`) und die Einheiten (`draw_units`).
        Definiert `draw_highlights_and_text()`, um dynamisch (jeden UI-Tick) Kachel-Umrandungen und Arbeiter-Anzahlen (mit 'highlight'-Tag) für zugewiesene Rohstoff-Felder zu zeichnen.
        Fängt Maus-Events ab (Links-, Rechtsklick, Hover, Leave).
        Leitet Events über Callbacks an die Handler weiter (`on_tile_select`, `on_tile_right_click`, `on_tile_hover`).
        Verwaltet das Tooltip-Fenster (`_on_mouse_move`, `refresh_tooltip_data`).

WorkerGroup (in worker_group.py)

    Zweck: Repräsentiert eine mobile Einheit von Arbeitern (Sammlern).
    
    Verantwortung:
    
        Definiert einen Zustandsautomaten (GOING_TO_RESOURCE, COLLECTING, RETURNING_TO_CAMP, DELIVERING, IDLE).
        Hält eine Referenz auf den `MapManager`.
        Bewegt sich entlang eines Pfades (`_move`, `_on_target_reached`).
        Definiert die `BASE_SPEED_PIXELS_SEC` (stark reduziert für Balancing) und Modifikatoren (`TERRAIN_MODIFIERS`, `LOAD_MODIFIER`).
        Berechnet die dynamische Bewegungsgeschwindigkeit (`_calculate_current_speed`) basierend auf Terrain (via `MapManager`), Beladungsstatus und ob die Bewegung diagonal erfolgt (schneller).
        Berechnet den dynamischen Nahrungsverbrauch basierend auf dem Status (Reise/Basis), wobei die spezifischen Raten (z.B. für Holzsammler vs. Steinsammler) bei der Initialisierung vom `MapInteractionHandler` übergeben werden.
        Sammelt Ressourcen am Ziel-Tile (`update`, prüft `target_tile.current_...`).
        Ruft den `on_delivery_callback` (aus `main.py`) auf, wenn der Status DELIVERING erreicht wird.
        `update(tick_rate_s, time_manager)`: Prüft `time_manager.time_of_day`. Wenn 'NIGHT', werden Arbeiter ins Lager zurückgeschickt (RETURNING_TO_CAMP) oder ins `IDLE` (Warten) versetzt. Wenn 'DAY', werden `IDLE`- und `DELIVERING`-Arbeiter reaktiviert (GOING_TO_RESOURCE).

Tile (in tile.py)

    Zweck: Datencontainer für den Zustand einer einzelne Kachel.
    
    Verantwortung:
    
        Speichert den Kachel-Typ (`tile_type`).
        Speichert Ressourcenbestände (z.B. `current_fruchtbestand`, `current_branches`, `small_stones`).
        Speichert die *Basis*-Regenerationsrate (z.B. `branch_production_rate`).
        Speichert den detaillierten Bodenzustand: `soil_temperature_celsius`, `soil_moisture_percent` und Nährstoffe (N, P, K).
        Hält die (reduzierte) `BASE_EVAPORATION_RATE_S`, um das Austrocknen des Bodens realistischer (langsamer) zu gestalten.
        Besitzt eine `update(tick_rate_s, weather_manager, time_manager)`-Methode (aufgerufen von `game_loop`).
        Die `update`-Methode simuliert die Veränderung der Bodentemperatur (Angleichung an Lufttemperatur und Sonneneinstrahlung).
        Die `update`-Methode simuliert die Veränderung der Bodenfeuchtigkeit (Niederschlag vs. Verdunstung, beeinflusst durch Wind und Luftfeuchte).
        Die `update`-Methode berechnet die `soil_fertility_percent` (0-1) basierend auf einer Formel aus Feuchtigkeit, Temperatur und Nährstoffen.
        Die `update`-Methode berechnet die `effective_frucht_regeneration_rate` (Basisrate * Fruchtbarkeit).
        Die `update`-Methode regeneriert Früchte basierend auf der *effektiven* Rate und verbraucht dabei Nährstoffe.
        Die `update`-Methode regeneriert passiv (langsam) Nährstoffe (Verrottung), wenn der Boden feucht ist.
        Regeneriert Äste (im Wald) basierend auf der (jetzt niedrigeren) `branch_production_rate`.

ResearchManager (in research_manager.py)

    Zweck: Verwaltung des Forschungsbaums und der "Geistesblitz"-Event-Logik.
    
    Verantwortung:
    
        Hält die Definitionen aller Forschungen (`research_data`) inklusive Kosten, Dauer, Voraussetzungen und Status (LOCKED, UNLOCKED, COMPLETING, COMPLETED).
        Hält Koordinaten (`coords`) für die visuelle Darstellung im Baum.
        Stellt Methoden zur Statusprüfung (`is_completed`, `check_prerequisites`) und -änderung (`unlock_research`, `start_research`, `complete_research`) bereit.
        Hält eine Datenstruktur, die realistische "Geistesblitz"-Szenarien direkt mit einer logisch passenden Erfolgs-Antwort verknüpft (`event_scenarios`).
        Hält thematisch getrennte Pools für logisch passende Fehlschläge-Antworten (`event_options`, `research_events`).
        Generiert "Geistesblitz"-Events (`get_geistesblitz_event_data`), indem ein Szenario-Erfolgs-Paar ausgewählt und mit passenden Fehlschlägen kombiniert wird.

EventWindow (in event_window.py)

    Zweck: Modales Popup-Fenster für "Geistesblitz"-Events.
    
    Verantwortung:
    
        Erstellt ein modales `Toplevel`-Fenster (`grab_set`), das über dem Hauptfenster bleibt.
        Zeigt einen Titel, einen Beschreibungstext und eine variable Anzahl von Buttons (basierend auf `options`) an.
        Ruft einen `callback` mit dem Ergebnis (True/False) der gewählten Option auf und zerstört sich selbst (`_handle_choice`).

ActionHandler (in action_handler.py)

    Zweck: Bündelt Aktionen, die direkt über Buttons im Haupt-UI ausgelöst werden (Rollen-Management, Simulation-Steuerung).
    
    Verantwortung:
    
        Hält Referenzen auf `game` und `ui_manager`.
        Stellt Methoden zur Rekrutierung (`rekrutiere_...`, inkl. `rekrutiere_jaeger`) und Entlassung (`entlasse_...`, inkl. `entlasse_jaeger`) bereit.
        Stellt sicher, dass bei Rekrutierung/Entlassung von Forschern *nur* der 'unassigned_forscher'-Pool (die verfügbaren Forscher) modifiziert wird, nicht der Pool der aktiven Forscher ('forscher').
        `set_speed`: Setzt die Spielgeschwindigkeit UND aktualisiert (via `ui_manager`) den Wert des Sliders (`speed_slider_var`) auf den korrekten Index ("Snap").
        `set_speed_from_slider`: Rundet den Slider-Wert und ruft `set_speed` auf.
        `toggle_pause`: Ruft beim Fortsetzen `set_speed` auf (anstatt die Variable direkt zu setzen), um den Slider-Wert korrekt zu setzen.
        Startet den `game.game_loop()` neu, wenn das Spiel aus der Pause geholt wird.
        Greift auf `game` für Spielzustands-Änderungen zu (z.B. `stammesmitglieder_frei`).
        Ruft `ui_manager.add_to_log()` für Feedback auf.

MapInteractionHandler (in map_interaction_handler.py)

    Zweck: Bündelt komplexe Interaktionen, die die Karte involvieren (Auswahl, Tooltips, Rechtsklick).
    
    Verantwortung:
    
        Hält Referenzen auf `game` und `ui_manager`.
        Startet Auswahlprozesse (`start_..._selection`), liest `amount` jetzt aus `ui_manager.overview_tab`, validiert sie und setzt `game.selection_mode`.
        Ruft `ui_manager.add_to_log()` und `ui_manager.open_map()` auf.
        Verarbeitet die Kartenauswahl (`on_map_tile_selected`), validiert das Ziel (basierend auf `game.selection_mode`).
        Ermittelt die korrekten, hierarchischen Nahrungsverbrauchs-Raten (z.B. `NAHRUNG_VERBRAUCH_STONE_SAMMLER_BASIS_SEC`) aus `constants.py` (via `game`).
        Ermittelt die korrekte Tragekapazität (z.B. `game.holzsammler_capacity`).
        Erstellt eine newe `WorkerGroup` und übergibt diese spezifischen Nahrungs-Raten und die Kapazität.
        Verarbeitet Rechtsklicks (`on_map_tile_right_click`) und zeigt das Kontextmenü (`game.context_menu`).
        Implementiert die Logik für "Zurückrufen" (`recall_workers_from_tile`) und "Fusionieren" (`merge_groups_on_tile`), wobei beim Fusionieren ebenfalls die korrekten Raten an die neue Gruppe übergeben werden.
        Stellt Daten für den Tooltip bereit (`on_map_tile_hover(x, y)`), das von `MapWindow` aufgerufen wird. Zeigt jetzt Ressourcen UND detaillierte Bodendaten (Temp, Feuchte, Fruchtbarkeit, Nährstoffe) an.

ResearchHandler (in research_handler.py)

    Zweck: Bündelt die Interaktionslogik für das Starten, Updaten und Auslösen von Forschungen.
    
    Verantwortung:
    
        Hält Referenzen auf `game` und `ui_manager`.
        `on_start_research`: Validiert Kosten/Arbeiter, ändert den Spielzustand (`game.current_research_project`) und aktualisiert den `ResearchTab` (`ui_manager.research_tab.update()`).
        `update_active_research`: Berechnet `effizienz_bonus` (0.5-1.0) basierend auf `game.sozialer_zusammenhalt_percent`.
        `update_active_research`: Aktualisiert den Forschungsfortschritt (modifiziert durch `effizienz_bonus`) und aktualisiert bei Abschluss den `ResearchTab`.
        `check_research_trigger`: Modifiziert die `chance` eines Geistesblitzes basierend auf `game.sozialer_zusammenhalt_percent`.
        `check_research_trigger`: Löst "Geistesblitz"-Events aus (z.B. durch `game_loop` oder `on_resource_delivered` in `main` aufgerufen).
        `on_geistesblitz_result`: Verarbeitet das Ergebnis des `EventWindow` und ruft `ui_manager.add_to_log()` auf.

PlotManager (in plot_manager.py)

    Zweck: Kapselt die `matplotlib`-Logik zur Integration eines Echtzeit-Diagramms in den "Bilanz"-Tab.
    
    Verantwortung:
    
        Initialisiert eine `matplotlib`-Figur und -Achse (`self.fig`, `self.ax`) unter Verwendung des `theme`-Dicts.
        Definiert Farben für Ressourcen, Stamm-Status und Wetter-Parameter.
        Stellt `embed_plot` bereit, um das `FigureCanvasTkAgg` in einem `tkinter`-Frame zu platzieren.
        Unterstützt jetzt `'auto'`-Skalierung für Y-Achsen-Limits (z.B. für Luftdruck), um feine Schwankungen sichtbar zu machen.
        Stellt `update_plot` bereit, die (X-Werte, Y-Werte, Ressourcennamen, Zeitfenster in Sek., aktuelle Spielzeit in Sek., `y_limit_max`) entgegennimmt.
        Räumt die Achse (`ax.clear()`), wendet das Theme (`_apply_theme_styling`) an, zeichnet die Daten (`ax.plot`, `ax.fill_between`) und setzt die Y-Achsen-Limits.
        Setzt das Y-Limit abhängig von `is_resource` oder manuell übergebenem Limit (z.B. für Temp/Wind/'auto' für Druck).
        Setzt das X-Achsen-Label auf "Zeit (Minuten seit Start)".
        Setzt die X-Achsen (`ax.set_xlim(start_x, end_x)`) dynamisch:
            - Wenn Spielzeit < Fenster: `start_x = 0`, `end_x = fenster_minuten`.
            - Wenn Spielzeit > Fenster: `start_x = aktuelle_zeit_min - fenster_minuten`, `end_x = aktuelle_zeit_min` (scrollendes Fenster).
        Zeichnet das Canvas neu (`canvas.draw_idle()`).

BuildingManager (in building_manager.py)

    Zweck: Verwaltung der Daten und des Zustands aller Gebäude im Lager.
    
    Verantwortung:
    
        Hält die Definitionen aller Gebäude (`self.buildings`) inklusive Name, Level, Beschreibung, Kosten, Boni, Risiken, Arbeiter (max/zugewiesen) und Bild-Dateiname (`image_file`).
        Stellt Methoden zur Datenabfrage bereit (`get_building_data`, `get_all_building_ids`).
        Implementiert die (Dummy-)Logik für Aktionen, die den Gebäude-Zustand ändern (`upgrade_building`, `assign_worker`, `remove_worker`).
        Stellt Helfer-Methoden für `main.py` bereit: `get_total_workers` (Gesamtzahl der zugewiesenen Arbeiter), `get_all_assigned_workers_by_building` (Dict für Hunger-Logik) und `get_total_nahrungsverbrauch_sec` (berechnet den Gesamt-Nahrungsverbrauch).

BuildingHandler (in building_handler.py)

    Zweck: Verarbeitet UI-Interaktionen aus dem "Lager"-Tab (Gebäude).
    
    Verantwortung:
    
        Hält Referenzen auf `game` und `ui_manager`.
        `on_upgrade_building`: Prüft Kosten (`game.kann_kaufen`), ruft `game.bezahle_kosten` und `game.building_manager.upgrade_building` auf.
        `on_assign_worker`: Prüft `self.game.stammesmitglieder_frei` und `data['workers_max']`, ruft `game.building_manager.assign_worker` und reduziert `game.stammesmitglieder_frei`.
        `on_remove_worker`: Prüft `data['workers_assigned'] > 0`, ruft `game.building_manager.remove_worker` auf und erhöht `game.stammesmitglieder_frei`.
        Ruft `ui_manager.add_to_log()` für Feedback auf.

TimeManager (in time_manager.py) (GEÄNDERT)

    Zweck: Kapselt die astronomische Spielzeit-Logik (Tag/Nacht/Jahreszeit).
    
    Verantwortung:
    
        Hält die Zeit-Konstanten (`SECONDS_PER_DAY`, `DAYS_PER_SEASON` etc.).
        Definiert die Start/End-ProzentSätze für den Tag (z.B. `DAY_START_PERCENT`), um eine 7-Stunden-Nacht zu implementieren.
        Speichert den Spielzustand der Zeit (`game_time_seconds_total`, `current_day_total`, `current_season`, `time_of_day`).
        Wird vom `game_loop` (in `main.py`) mit `update(tick_rate_s)` aufgerufen.
        **Berechnet bei jedem Update die aktuellen Zeit-Werte (Tag, Nacht, Jahreszeit) basierend auf den neuen Start/End-Prozenten.**
        **Berechnet die `base_temperature_celsius` als stetige Sinus-Kurve über das gesamte Jahr (keine harten Sprünge mehr).**
        **Berechnet eine dynamische Tages-Amplitude, die im Sommer stärker schwankt als im Winter.**
        **Berechnet `current_solar_radiation_base` als stetige Sinus-Kurve während des Tages.**
        Stellt eine Methode (`get_display_strings`) bereit, die formatierte Strings für die GUI (z.B. "Jahr 1, Frühling (Tag 1)") zurückgibt.

WeatherManager (in weather_manager.py) (GEÄNDERT)

    Zweck: Kapselt die atmosphärische Wetter-Logik.
    
    Verantwortung:
    
        Hält eine Referenz auf den `TimeManager`, um Basis-Werte zu erhalten.
        Wird vom `game_loop` (nach dem `TimeManager`) aufgerufen.
        **Implementiert einen Luftdruck-Drift mit dynamischer Rückstellkraft (Mean Reversion nur bei Extremwerten) und Diurnalem Zyklus, um realistische Wetterphasen zu ermöglichen. Der Random Walk wurde korrigiert, um eine symmetrische Drift (Anstieg und Fall) zu gewährleisten.**
        **Koppelt Bewölkung direkt an Druckschwellen (High/Low) + Rauschen.**
        **Simuliert Wind mittels "Random Walk" statt Sinus-Kurven für organischeres Verhalten.**
        **Berechnet `current_apparent_temp_celsius` differenziert nach Windchill (<10°C) und Heat Index (>21°C).**
        Berechnet die *finalen* Umweltwerte:
            `current_temperature_celsius` (modifiziert durch Wolken/Tag/Nacht).
            `current_humidity_percent` (Basis + Regen/Wolken - Temp).
            `current_solar_radiation_w_m2` (blockiert durch Wolken).
            `current_precipitation_mm_hr` (Kombination aus Wolken- und Druck-Wahrscheinlichkeit).
        Stellt `get_display_strings` für die `StatusBar` bereit (inkl. Druck-Trend-Pfeil).

3. Wichtige Attribute (Spielzustand)

    **In constants.py (Konstanten):**
    `NAHRUNG_VERBRAUCH_..._SEC`
    `NAHRUNG_VERBRAUCH_STAMM_SEC`
    `NAHRUNG_VERBRAUCH_KIND_SEC`
    `NAHRUNG_VERBRAUCH_FORSCHER_UNTATIG_SEC`
    `NAHRUNG_VERBRAUCH_FORSCHER_AKTIV_SEC`
    `NAHRUNG_VERDERB_RATE_PROZENT_SEC`
    `HYGIENE_ABNAHME_PRO_KOPF_SEC`
    `KRANKHEIT_RISIKO_HYGIENE_SCHWELLE`
    `KRANKHEIT_DAUER_SEC`
    `VERLETZUNG_DAUER_SEC`
    `VERLETZUNG_RISIKO_..._MIN`
    `PARASITEN_NAHRUNGS_MALUS`
    `ERN_NAHRUNGS_PUFFER_TAGE`
    `SMOOTHING_INTERVAL_SEC`
    `PLOT_LOG_INTERVAL_SEC`
    `TRIBE_PLOT_STATUS_KEYS`
    `TRIBE_PLOT_TIMESPANS`
    `WEATHER_PLOT_STATUS_KEYS`
    `WEATHER_PLOT_MAX_HISTORY_SEC`
    `SPEED_LEVELS`
    `SECONDS_PER_GAME_DAY`
    `TRIBE_TAB_INFO_TEXTS`
    `THEME`
    `ROLE_DISPLAY_NAMES`
    `ENV_CHANGE_RATE_TEMP`, `ENV_CHANGE_RATE_PRESSURE`, `ENV_CHANGE_RATE_WIND`
    `WIND_GUST_INTENSITY`, `WIND_NOISE_SPEED`
    `SEASONAL_WEATHER_DEFAULTS`
    `PRECIP_DISPLAY_THRESHOLD_MM`
    `YEAR_TEMP_MIN`, `YEAR_TEMP_MAX`
    `RESEARCH_NODE_WIDTH`, `RESEARCH_GRID_...`
    `PRESSURE_DIURNAL_AMPLITUDE_HPA`, `PRESSURE_DIURNAL_FREQUENCY`

    **In StoneAgeIdle (Attribute):**
    `self.nahrung`, `self.aeste`, `self.staemme`, `self.stein`
    `self.stammesmitglieder_frei`, `self.kinder_total`, `self.kinder_wachstum`
    `self.unassigned_nahrungssammler`, `self.unassigned_holzsammler`...
    `self.forscher`
    `self.unassigned_forscher`
    `self.jaeger`
    `self.jaeger_unlocked` (bool)
    `self.hygiene_percent`
    `self.sozialer_zusammenhalt_percent`
    `self.parasiten_befall_percent`
    `self.ernaehrung_percent`
    `self.verletzungsrisiko_percent` (NEU: Gewichteter Durchschnitt)
    `self.kranke_mitglieder`, `self.verletzte_mitglieder`
    `self.kranke_liste`, `self.verletzte_liste`
    `self.current_speed_level`
    `self.time_manager` (TimeManager)
    `self.weather_manager` (WeatherManager)
    `self.tribe_manager` (TribeManager)
    `self.stats_manager` (StatsManager)
    `self.ui_manager` (UIManager)
    `self.lager_tile_data: (Tile)`
    `self.game_over: (bool)`
    
    **In StatsManager (Attribute):**
    `self.nahrung_verbrauch_stats: (Dict)`
    `self.group_stats: (Dict)` (Inkl. `verletzung_risk_breakdown`, `verletzung_risk_mod_reasons`)
    `self.resource_history: (Dict[str, List[Tuple[float, float]]])`
    `self.gefilterte_raten_sec: (Dict[str, float])`
    `self.long_term_resource_history: (Dict[str, List[Tuple[float, float]]])`
    `self.group_stats_history: (Dict[str, List[Tuple[float, float]]])`
    `self.weather_history: (Dict[str, List[Tuple[float, float]]])`
    `self.last_plot_log_time: (float)`
    
    **In Tile:**
    `self.current_fruchtbestand`
    `self.soil_temperature_celsius`
    `self.soil_moisture_percent`
    `self.effective_frucht_regeneration_rate`
    `self.soil_fertility_percent`
    
    **In WorkerGroup (Konstanten):**
    `IDLE = 5`
    `BASE_SPEED_PIXELS_SEC`
    `TERRAIN_MODIFIERS`
    
    **In TimeManager:**
    `self.game_time_seconds_total: (float)`
    `self.base_temperature_celsius` (float)
    `self.current_solar_radiation_base` (float)
    
    **In WeatherManager:**
    `self.current_temperature_celsius` (float)
    `self.current_apparent_temp_celsius` (float)
    `self.current_pressure_hpa` (float)
    `self.pressure_trend_target` (float)
    `self.current_cloud_coverage_percent` (float)
    `self.current_humidity_percent` (float)
    `self.current_precipitation_mm_hr` (float)
    `self.current_weather_state_display` (str)
    `self._wind_trend` (float)
    `self._cloud_noise_value` (float)
    `self._current_gust` (float)

    **In MapManager (Konstanten):**
    `DEFAULT_RESOURCES`
    `DEFAULT_WALD_MAX_BRANCHES`
    `DEFAULT_WALD_BRANCH_RATE`
    `DEFAULT_LAGER_FRUECHTE`
    `DEFAULT_FRUECHTE_WALD`
    `DEFAULT_FRUECHTE_WIESE`
    `DEFAULT_FRUECHTE_STEINBRUCH`
    
    **In MapWindow (Konstanten):**
    `COLORS["highlight_border"]`
    `COLORS["highlight_text"]`