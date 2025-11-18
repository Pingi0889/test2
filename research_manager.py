# DATEI: research_manager.py
import random

class ResearchManager:
    """
    Verwaltet den Zustand aller Forschungen im Spiel.
    Enthält jetzt auch die Logik für "Geistesblitz"-Event-Optionen.
    """
    
    # Forschungsstatus
    LOCKED = 0
    UNLOCKED = 1
    COMPLETED = 2
    COMPLETING = 3 # Forschung läuft gerade
    
    # Event-Optionstypen
    SUCCESS = True
    FAILURE = False

    def __init__(self):
        # --- GEÄNDERT: Forschungsdaten mit 'coords' (Spalte, Reihe) für Visualisierung ---
        # coords: (Spalte (0=Links), Reihe (0=Oben))
        self.research_data = {
            'lagerfeuer': {
                'name': 'Lagerfeuer',
                'description': 'Ein kontrolliertes Feuer. Spendet Wärme und Licht.',
                'status': self.LOCKED,
                'cost': {'aeste': 50, 'stein': 10},
                'duration_sec': 10, 
                'worker_cost': 1,   
                'prerequisites': [],
                'coords': (0, 0) # Wurzel
            },
            'steinwerkzeuge': {
                'name': 'Einfache Steinwerkzeuge',
                'description': 'Scharfe Steine an Stöcken. Erhöht die Effizienz.',
                'status': self.LOCKED,
                'cost': {'aeste': 100, 'stein': 50},
                'duration_sec': 30, 
                'worker_cost': 2,   
                'prerequisites': ['lagerfeuer'],
                'coords': (1, 0) # Spalte 1 (rechts von Lagerfeuer), Reihe 0 (gleiche Höhe)
            },
        }
        
        # --- Szenarien ---
        self.event_scenarios = {
            'lagerfeuer': [
                ("Ein Arbeiter starrt auf glimmendes Moos, das zwischen zwei Ästen klemmt, die im Wind stark aneinander gerieben wurden.\n\n"
                 "'Dieses Glimmen... wenn wir es füttern könnten?'",
                 'f_success_füttern'), 
                 
                ("Ein Sammler reibt zwei trockene Äste aneinander, um sich die Hände zu wärmen. Es wird merklich heißer und fängt leicht an zu rauchen.\n\n"
                 "'Kalt... Wenn ich diese Reibung nur... heißer machen könnte...'",
                 'f_success_reiben'), 
                 
                ("Ein Jäger blickt auf einen vom Blitz getroffenen, glimmenden Baumstumpf.\n\n"
                 "'Fleisch, das *heiß* war... schmeckt besser. Wie können wir das selbst machen?'",
                 'f_success_pusten'), 
                 
                ("In der Ferne heult ein Wolf. Die Gruppe rückt im Dunkeln ängstlich zusammen.\n\n"
                 "'Bestien... sie fürchten das helle Licht des Blitzes. Wir brauchen unser eigenes Licht...'",
                 'f_success_eindämmen'), 
                 
                ("Ein Funke springt von einem Feuerstein auf trockenes Moos und es beginnt zu glimmen. Der Arbeiter starrt fasziniert darauf.\n\n"
                 "'Diese Wärme... sie kommt nicht von der Sonne...'",
                 'f_success_pusten'), 
                 
                ("Ein Kind spielt mit zwei Stöcken und reibt sie schnell aneinander. Es fängt an zu rauchen.\n\n"
                 "'Rauch... wo Rauch ist, ist auch Wärme. Was, wenn man weiter reibt?'",
                 'f_success_bohren'), 
                 
                ("Nach einem Waldbrand finden Sammler verkohltes, aber trockenes Holz.\n\n"
                 "'Dieses schwarze Holz... es glüht noch. Wir sollten etwas davon mitnehmen.'",
                 'f_success_sammeln'), 
                 
                ("Ein Sammler tritt versehentlich mit einem Feuerstein auf einen 'Narrengold'-Brocken (Pyrit). Es funkt hell auf.\n\n"
                 "'Ein Funke! Wenn wir nur wüssten, wie man ihn... fängt?'",
                 'f_success_fangen'), 
                 
                ("Beim Versuch, ein Loch in einen Ast zu bohren, wird der Kontaktpunkt sehr heiß.\n\n"
                 "'Heiß... fast heiß genug, um dieses trockene Laub hier zu entzünden...'",
                 'f_success_bohren'), 
                 
                ("Ein Arbeiter findet einen trockenen Pilz (Zunderschwamm). Er ist faserig und leicht.\n\n"
                 "'Dieses Zeug... es sieht aus, als würde es leicht brennen.'",
                 'f_success_fangen'), 
            ],
            'steinwerkzeuge': [
                ("Ein Jäger beschwert sich, dass seine Beute immer entkommt.\n\n"
                 "'Dieser dumme Stock ist zu stumpf! Wenn ich nur etwas... Schärferes hätte...'",
                 't_success_schleifen'), 
                 
                ("Ein Sammler versucht, eine harte Nuss mit einem Stein zu öffnen. Der Stein zersplittert und hinterlässt eine scharfe Kante.\n\n"
                 "'Diese Kante... sie ist schärfer als mein Fingernagel...'",
                 't_success_häuten'), 
                 
                ("Ein Bär greift das Lager an. Ein Arbeiter wirft einen spitzen Stein. Der Bär zieht sich zurück.\n\n"
                 "'Spitze Steine... fliegen besser. Was, wenn der Stein an einem Stock wäre?'",
                 't_success_binden'), 
                 
                ("Ein Arbeiter schlägt zwei Feuersteine aneinander. Ein scharfer Splitter bricht ab.\n\n"
                 "'Dieser Splitter ist scharf... aber wie macht man mehr davon, ohne sich zu verletzen?'",
                 't_success_abschlagen'), 
                 
                ("Sammler bringen Körner zurück, aber sie sind steinhart und ungenießbar.\n\n"
                 "'Diese Körner brechen uns die Zähne. Wie können wir sie essen?'",
                 't_success_mahlen'), 
                 
                ("Ein Arbeiter hat einen guten Kernstein, aber die Kante ist zu grob. Mit einem harten Stein zersplittert er nur unkontrolliert.\n\n"
                 "'Ich brauche mehr Kontrolle über den Abspliss...'",
                 't_success_weichhammer'), 
            ]
        }
        
        # --- Event-Antworten ---
        self.event_options = {
            # --- Erfolg-Optionen (Lagerfeuer) ---
            'f_success_füttern': ("...das Glimmen mit trockenem Laub und Reisig füttern.", self.SUCCESS),
            'f_success_eindämmen': ("...einen Kreis aus Steinen darum bauen, um es einzudämmen.", self.SUCCESS),
            'f_success_pusten': ("...vorsichtig darauf pusten, um die Glut anzufachen.", self.SUCCESS),
            'f_success_sammeln': ("...mehrere glimmende Stücke zusammentragen.", self.SUCCESS),
            'f_success_reiben': ("...den Ast schneller und härter reiben, bis es raucht.", self.SUCCESS), 
            'f_success_bohren': ("...einen harten Stock in einem weichen Holzstück drehen (Feuerbohrer).", self.SUCCESS), 
            'f_success_fangen': ("...trockenes Zunder (Moos/Pilz) unter den Funkenflug halten.", self.SUCCESS), 

            # --- Erfolg-Optionen (Steinwerkzeuge) ---
            't_success_binden': ("...den Stein mit einer Tiersehne an den Stock binden.", self.SUCCESS),
            't_success_abschlagen': ("...einen anderen Stein nutzen, um gezielt Splitter abzuschlagen.", self.SUCCESS),
            't_success_häuten': ("...den scharfen Splitter als Messer zum Häuten verwenden.", self.SUCCESS),
            't_success_mahlen': ("...einen flachen Stein nutzen, um damit Körner zu zermahlen.", self.SUCCESS),
            't_success_schleifen': ("...den Stein an einem Felsen wetzen, um die Spitze zu schärfen.", self.SUCCESS), 
            't_success_weichhammer': ("...einen Ast (Weichhammer) nutzen, um die Kante feiner zu bearbeiten.", self.SUCCESS),

            # --- Misserfolg-Optionen (Generisch) ---
            'g_fail_01': ("...es ignorieren und weiterarbeiten.", self.FAILURE),
            'g_fail_02': ("...den Gedanken als Zeitverschwendung abtun.", self.FAILURE),
            'g_fail_03': ("...den Arbeiter für seine Träumereien tadeln.", self.FAILURE),
            'g_fail_04': ("...die Wolken beobachten.", self.FAILURE),
            'g_fail_05': ("...überlegen, was es zum Abendessen gibt.", self.FAILURE),
            'g_fail_06': ("...die Idee für später aufheben und vergessen.", self.FAILURE),
            'g_fail_07': ("...den Schamanen befragen, der es als schlechtes Omen sieht.", self.FAILURE),
            'g_fail_08': ("...ein Nickerchen machen.", self.FAILURE), 
            'g_fail_09': ("...den merkwürdigen Fund mit Matsch bewerfen.", self.FAILURE), 
            'g_fail_10': ("...sich Sorgen über das Wetter machen.", self.FAILURE),

            # --- Misserfolg-Optionen (Feuer) ---
            'f_fail_01': ("...Angst bekommen und die Glut austreten.", self.FAILURE),
            'f_fail_02': ("...schnell Wasser darüber schütten, es ist zu gefährlich.", self.FAILURE),
            'f_fail_03': ("...die Glut mit Sand bedecken.", self.FAILURE),
            'f_fail_04': ("...den rauchenden Ast ins Wasser werfen.", self.FAILURE),
            'f_fail_05': ("...darauf herumtanzen, um es zu löschen.", self.FAILURE), 
            'f_fail_06': ("...versuchen, den Rauch in einen Beutel zu fangen.", self.FAILURE),
            'f_fail_07': ("...den rauchenden Stock als Waffe gegen ein Wildschwein einsetzen.", self.FAILURE),

            # --- Misserfolg-Optionen (Stein) ---
            't_fail_01': ("...den scharfen Splitter wegwerfen, zu gefährlich.", self.FAILURE),
            't_fail_02': ("...den Stein ins Wasser werfen, um zu sehen, ob er schwimmt.", self.FAILURE),
            't_fail_03': ("...den Stein als Hammer benutzen, um Nüsse zu knacken.", self.FAILURE),
            't_fail_04': ("...den kaputten Stock wegwerfen.", self.FAILURE),
            't_fail_05': ("...den Stein als Schmuck um den Hals hängen.", self.FAILURE), 
            't_fail_06': ("...versuchen, mit dem Stock nach Fischen zu stechen.", self.FAILURE),
            't_fail_07': ("...den scharfen Stein bewundern und als Amulett behalten.", self.FAILURE),
            't_fail_08': ("...den Stock anspitzen, indem er ihn im Feuer verbrennt.", self.FAILURE),
        }
        
        # --- Fehlschlag-Pools ---
        self.research_events = {
            'lagerfeuer_failure': [
                'g_fail_01', 'g_fail_02', 'g_fail_03', 'g_fail_04', 'g_fail_05', 
                'g_fail_06', 'g_fail_07', 'g_fail_08', 'g_fail_09', 'g_fail_10',
                'f_fail_01', 'f_fail_02', 'f_fail_03', 'f_fail_04', 'f_fail_05', 
                'f_fail_06', 'f_fail_07'
            ],
            
            'steinwerkzeuge_failure': [
                'g_fail_01', 'g_fail_02', 'g_fail_03', 'g_fail_04', 'g_fail_05', 
                'g_fail_06', 'g_fail_07', 'g_fail_08', 'g_fail_09', 'g_fail_10',
                't_fail_01', 't_fail_02', 't_fail_03', 't_fail_04', 't_fail_05', 
                't_fail_06', 't_fail_07', 't_fail_08'
            ]
        }

    def is_locked(self, research_id):
        if research_id in self.research_data:
            return self.research_data[research_id]['status'] == self.LOCKED
        return False
        
    def is_completed(self, research_id):
        if research_id in self.research_data:
            return self.research_data[research_id]['status'] == self.COMPLETED
        return False

    def unlock_research(self, research_id):
        if research_id in self.research_data and self.is_locked(research_id):
            self.research_data[research_id]['status'] = self.UNLOCKED
            print(f"Forschung freigeschaltet: {self.research_data[research_id]['name']}")
            return True
        return False
        
    def get_research_details(self, research_id):
        return self.research_data.get(research_id)
        
    def start_research(self, research_id):
        if self.research_data[research_id]['status'] == self.UNLOCKED:
            self.research_data[research_id]['status'] = self.COMPLETING
            
    def complete_research(self, research_id):
        if self.research_data[research_id]['status'] == self.COMPLETING:
            self.research_data[research_id]['status'] = self.COMPLETED
            
    def check_prerequisites(self, research_id):
        details = self.get_research_details(research_id)
        if not details:
            return False
            
        for prereq_id in details['prerequisites']:
            if not self.is_completed(prereq_id):
                return False
        return True

    def get_research_status_list(self):
        """Gibt eine Liste aller sichtbaren Forschungen zurück."""
        status_list = []
        status_map = {
            self.UNLOCKED: "Verfügbar",
            self.COMPLETED: "Abgeschlossen",
            self.COMPLETING: "In Arbeit..."
        }
        
        for research_id, data in self.research_data.items():
            if data['status'] == self.LOCKED:
                continue
                
            name = data['name']
            status_text = status_map.get(data['status'], "Unbekannt")
            status_list.append((research_id, name, status_text))
            
        return status_list
        
    def get_geistesblitz_event_data(self, research_id):
        if (research_id not in self.research_data or 
            research_id not in self.event_scenarios):
            return None, []
            
        scenario_pool = self.event_scenarios[research_id]
        event_text, correct_id = random.choice(scenario_pool)
        
        failure_key = research_id + '_failure'
        if failure_key not in self.research_events: 
            return None, []
        
        failure_ids = self.research_events[failure_key]
        num_wrong_options = random.randint(2, 4)
        chosen_failure_ids = random.sample(failure_ids, k=min(num_wrong_options, len(failure_ids)))
        
        options_list = []
        if correct_id in self.event_options:
             options_list.append(self.event_options[correct_id]) 
        else:
             return None, []

        for fail_id in chosen_failure_ids:
            if fail_id in self.event_options:
                options_list.append(self.event_options[fail_id]) 
            
        random.shuffle(options_list)
        return event_text, options_list
