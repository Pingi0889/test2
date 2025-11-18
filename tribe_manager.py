# DATEI: tribe_manager.py
# GEÄNDERTE DATEI: tribe_manager.py
import math
import random

# Importiere die Konstanten
import constants as const

class TribeManager:
    """
    Verwaltet den Zustand des Stammes, einschließlich Bevölkerung, Gesundheit,
    Hunger, Moral und passiver Aktionen.
    """
    def __init__(self, game_instance, ui_manager):
        self.game = game_instance
        self.ui_manager = ui_manager

    # --------------------------------------------------------------------------
    # --- Haupt-Update-Methoden (aufgerufen von main.game_loop) ---
    # --------------------------------------------------------------------------

    def update_gruppen_parameter(self, tick_rate_s):
        """Aktualisiert passive Werte (Hygiene, Toxin, Zusammenhalt) und löst Risiken aus."""
        
        stats = self.game.stats_manager.group_stats
        
        total_pop = self.game.get_total_stammesmitglieder_gesamt()
        if total_pop == 0:
            # Reset Stats wenn leer
            stats['hygiene_abnahme_rate_sec'] = 0.0
            stats['hygiene_regen_mod'] = 1.0
            stats['zusammenhalt_aenderung_rate_sec'] = 0.0
            stats['parasiten_aenderung_rate_sec'] = 0.0
            stats['krankheit_chance_pro_sec'] = 0.0
            stats['verletzung_risk_avg_percent'] = 0.0
            stats['verletzung_risk_max_percent'] = 0.0
            stats['verletzung_risk_status_mod'] = 1.0
            stats['verletzung_risk_mod_reasons'] = []
            stats['verletzung_risk_breakdown'] = []
            self.game.verletzungsrisiko_percent = 0.0
            return
            
        # 1. Hygiene
        hygiene_abnahme_rate_sec = (total_pop * const.HYGIENE_ABNAHME_PRO_KOPF_SEC)
        regen_mod = 1.0
        if self.game.weather_manager.current_precipitation_mm_hr > 0:
            regen_mod = const.HYGIENE_ABNAHME_REGEN_MOD
            
        hygiene_abnahme_tick = (hygiene_abnahme_rate_sec * regen_mod) * tick_rate_s
        self.game.hygiene_percent = max(0.0, self.game.hygiene_percent - hygiene_abnahme_tick)
        
        stats['hygiene_abnahme_rate_sec'] = hygiene_abnahme_rate_sec
        stats['hygiene_regen_mod'] = regen_mod
        
        # 2. Toxin-Abbau
        toxin_abbau = const.TOXIN_ABBAU_RATE_SEC * tick_rate_s
        self.game.toxin_belastung_percent = max(0.0, self.game.toxin_belastung_percent - toxin_abbau)
        
        # 3. Sozialer Zusammenhalt
        zusammenhalt_aenderung_rate_sec = 0.0
        if self.game.nahrung < 0:
            zusammenhalt_aenderung_rate_sec = -const.ZUSAMMENHALT_VERLUST_HUNGER
        elif self.game.nahrung > (total_pop * 10): 
            zusammenhalt_aenderung_rate_sec = const.ZUSAMMENHALT_GEWINN_UEBERFLUSS
            
        self.game.sozialer_zusammenhalt_percent = max(0.0, min(100.0, 
            self.game.sozialer_zusammenhalt_percent + (zusammenhalt_aenderung_rate_sec * tick_rate_s)
        ))
        stats['zusammenhalt_aenderung_rate_sec'] = zusammenhalt_aenderung_rate_sec
            
        # 4. Risiko: Krankheit (durch Hygiene)
        krankheit_chance_pro_sec = 0.0
        if self.game.hygiene_percent < const.KRANKHEIT_RISIKO_HYGIENE_SCHWELLE:
            krankheit_chance_pro_sec = (const.KRANKHEIT_RISIKO_CHANCE_PRO_SEC * total_pop)
            if random.random() < (krankheit_chance_pro_sec * tick_rate_s):
                self._trigger_krankheit_oder_verletzung(
                    'krank', 
                    const.KRANKHEIT_DAUER_SEC,
                    "Ein Stammesmitglied ist krank geworden!"
                )
        stats['krankheit_chance_pro_sec'] = krankheit_chance_pro_sec
        
        # 5. Parasitenbefall
        parasiten_aenderung_rate_sec = 0.0
        if self.game.hygiene_percent < const.PARASITEN_RISIKO_HYGIENE_SCHWELLE:
            parasiten_aenderung_rate_sec = const.PARASITEN_WACHSTUM_RATE_SEC
            self.game.parasiten_befall_percent = min(100.0, self.game.parasiten_befall_percent + (parasiten_aenderung_rate_sec * tick_rate_s))
        elif self.game.hygiene_percent > const.PARASITEN_HEILUNG_HYGIENE_SCHWELLE:
            parasiten_aenderung_rate_sec = -const.PARASITEN_HEILUNG_RATE_SEC
            self.game.parasiten_befall_percent = max(0.0, self.game.parasiten_befall_percent + (parasiten_aenderung_rate_sec * tick_rate_s))
        
        stats['parasiten_aenderung_rate_sec'] = parasiten_aenderung_rate_sec
            
        # 6. Verletzungsrisiko (NEU: Gewichteter Durchschnitt & Logik & Breakdown)
        
        # Globaler Modifikator durch schlechten Status (Ernährung/Toxin)
        risk_status_mod = 1.0
        mod_reasons = []
        
        if self.game.ernaehrung_percent < 30: 
            risk_status_mod += const.VERLETZUNG_RISIKO_STATUS_MOD
            mod_reasons.append(f"Ernährung < 30% (+{const.VERLETZUNG_RISIKO_STATUS_MOD:.1f})")
            
        if self.game.toxin_belastung_percent > 30: 
            risk_status_mod += const.VERLETZUNG_RISIKO_STATUS_MOD
            mod_reasons.append(f"Toxin > 30% (+{const.VERLETZUNG_RISIKO_STATUS_MOD:.1f})")

        # Variablen für Statistik-Berechnung
        total_risk_sum = 0.0
        max_single_risk = 0.0
        count_considered = 0
        breakdown_list = [] # Liste für die detaillierte UI-Anzeige

        # Helper für Berechnung und Anwendung
        def process_group(count, base_risk_min, pool_name):
            nonlocal total_risk_sum, max_single_risk, count_considered
            if count <= 0: return
            
            # Statistik
            current_risk = base_risk_min * risk_status_mod
            total_risk_sum += (current_risk * count)
            if current_risk > max_single_risk:
                max_single_risk = current_risk
            count_considered += count
            
            # Eintrag für Breakdown
            breakdown_list.append({
                'role': pool_name,
                'risk': current_risk,
                'count': count
            })
            
            # Logik (Verletzung auslösen)
            self._check_injury_risk(count, base_risk_min, risk_status_mod, tick_rate_s, pool_name)

        # A. Inaktive / Basis-Gruppen
        process_group(self.game.kinder_total, const.VERLETZUNG_RISIKO_KIND_MIN, 'kind')
        process_group(self.game.stammesmitglieder_frei, const.VERLETZUNG_RISIKO_FREI_MIN, 'frei')
        
        # Inaktive Spezialisten
        process_group(self.game.unassigned_nahrungssammler, const.VERLETZUNG_RISIKO_SAMMLER_PASSIV_MIN, 'unassigned_nahrung')
        process_group(self.game.unassigned_holzsammler, const.VERLETZUNG_RISIKO_SAMMLER_PASSIV_MIN, 'unassigned_holz')
        process_group(self.game.unassigned_steinsammler, const.VERLETZUNG_RISIKO_SAMMLER_PASSIV_MIN, 'unassigned_stein')
        process_group(self.game.unassigned_forscher, const.VERLETZUNG_RISIKO_FORSCHER_PASSIV_MIN, 'unassigned_forscher')
        
        # B. Aktive Spezialisten
        process_group(self.game.forscher, const.VERLETZUNG_RISIKO_FORSCHER_AKTIV_MIN, 'forscher')
        process_group(self.game.jaeger, const.VERLETZUNG_RISIKO_JAEGER_AKTIV_MIN, 'jaeger')
        
        # C. Aktive Sammler (WorkerGroups)
        # Wir gruppieren aktive Sammler nach Typ für die Anzeige
        active_groups_summary = {'food': 0, 'wood': 0, 'stone': 0}
        
        for group in self.game.worker_groups:
            if group.worker_count <= 0: continue
            
            risk_val = 0.0
            if group.resource_type == 'food':
                risk_val = const.VERLETZUNG_RISIKO_NAHRUNG_AKTIV_MIN
                active_groups_summary['food'] += group.worker_count
            elif group.resource_type == 'wood':
                risk_val = const.VERLETZUNG_RISIKO_HOLZ_AKTIV_MIN
                active_groups_summary['wood'] += group.worker_count
            elif group.resource_type == 'stone':
                risk_val = const.VERLETZUNG_RISIKO_STEIN_AKTIV_MIN
                active_groups_summary['stone'] += group.worker_count
            
            # Statistik (Berechnung pro Gruppe für exakten Durchschnitt)
            current_risk = risk_val * risk_status_mod
            total_risk_sum += (current_risk * group.worker_count)
            if current_risk > max_single_risk:
                max_single_risk = current_risk
            count_considered += group.worker_count
            
            # Logik (Pro Gruppe ausführen, damit Log-Nachricht spezifisch bleibt)
            injured_count = self._calculate_injuries(group.worker_count, risk_val, risk_status_mod, tick_rate_s)
            if injured_count > 0:
                actual_injured = min(group.worker_count, injured_count)
                group.worker_count -= actual_injured
                for _ in range(actual_injured):
                    self.game.verletzte_mitglieder += 1
                    self.game.verletzte_liste.append({
                        'zeit_verstrichen': 0.0,
                        'dauer': const.VERLETZUNG_DAUER_SEC,
                        'pool_herkunft': 'frei' 
                    })
                self.ui_manager.add_to_log(f"Ein Arbeiter der {group.resource_type}-Gruppe hat sich verletzt!", 'WARN')
        
        # Breakdown Einträge für aktive Gruppen hinzufügen (Zusammengefasst)
        if active_groups_summary['food'] > 0:
            breakdown_list.append({'role': 'active_food', 'risk': const.VERLETZUNG_RISIKO_NAHRUNG_AKTIV_MIN * risk_status_mod, 'count': active_groups_summary['food']})
        if active_groups_summary['wood'] > 0:
            breakdown_list.append({'role': 'active_wood', 'risk': const.VERLETZUNG_RISIKO_HOLZ_AKTIV_MIN * risk_status_mod, 'count': active_groups_summary['wood']})
        if active_groups_summary['stone'] > 0:
            breakdown_list.append({'role': 'active_stone', 'risk': const.VERLETZUNG_RISIKO_STEIN_AKTIV_MIN * risk_status_mod, 'count': active_groups_summary['stone']})

        # Statistik speichern
        avg_risk = 0.0
        if count_considered > 0:
            avg_risk = total_risk_sum / count_considered
            
        self.game.verletzungsrisiko_percent = avg_risk 
        
        stats['verletzung_risk_avg_percent'] = avg_risk
        stats['verletzung_risk_max_percent'] = max_single_risk
        stats['verletzung_risk_status_mod'] = risk_status_mod
        stats['verletzung_risk_mod_reasons'] = mod_reasons
        stats['verletzung_risk_breakdown'] = breakdown_list

    # --- NEU: Hilfsmethoden für Verletzungen ---

    def _calculate_injuries(self, count, risk_per_min, risk_mod, tick_s):
        """Berechnet statistisch, wie viele Personen in diesem Tick verletzt werden."""
        if count <= 0: return 0
        
        # Wahrscheinlichkeit, dass EINE Person in diesem Tick verletzt wird
        # risk_per_min ist z.B. 0.01 (für 0.01%)
        # Prozent in Dezimal: 0.01 / 100.0 = 0.0001
        risk_probability_per_sec = (risk_per_min / 100.0) / 60.0
        risk_probability_tick = risk_probability_per_sec * tick_s * risk_mod
        
        injuries = 0
        # Performance-Optimierung: Bei vielen Arbeitern nicht 100x random aufrufen.
        for _ in range(count):
            if random.random() < risk_probability_tick:
                injuries += 1
        return injuries

    def _check_injury_risk(self, count, risk_per_min, risk_mod, tick_s, pool_name):
        """Prüft Risiko für einen Standard-Pool und wendet Verletzung an."""
        injured_count = self._calculate_injuries(count, risk_per_min, risk_mod, tick_s)
        
        for _ in range(injured_count):
            # Entferne aus Pool
            success = self._remove_from_pool(pool_name)
            if success:
                self.game.verletzte_mitglieder += 1
                self.game.verletzte_liste.append({
                    'zeit_verstrichen': 0.0,
                    'dauer': const.VERLETZUNG_DAUER_SEC,
                    'pool_herkunft': pool_name 
                })
                
                # Log-Nachricht basierend auf Rolle
                role_names = {
                    'kind': 'Ein Kind',
                    'frei': 'Ein freier Arbeiter',
                    'forscher': 'Ein Forscher',
                    'jaeger': 'Ein Jäger',
                    'unassigned_nahrung': 'Ein wartender Sammler',
                    'unassigned_holz': 'Ein wartender Sammler',
                    'unassigned_stein': 'Ein wartender Sammler',
                    'unassigned_forscher': 'Ein wartender Forscher'
                }
                name = role_names.get(pool_name, "Ein Stammesmitglied")
                self.ui_manager.add_to_log(f"{name} hat sich verletzt!", 'WARN')

    def _remove_from_pool(self, pool_name):
        """Entfernt 1 Person aus dem angegebenen Pool. Gibt True zurück bei Erfolg."""
        if pool_name == 'kind':
            if self.game.kinder_total > 0:
                self.game.kinder_total -= 1
                if self.game.kinder_wachstum:
                    self.game.kinder_wachstum.pop(0)
                return True
        elif pool_name == 'frei':
            if self.game.stammesmitglieder_frei > 0:
                self.game.stammesmitglieder_frei -= 1
                return True
        elif pool_name == 'unassigned_nahrung':
            if self.game.unassigned_nahrungssammler > 0:
                self.game.unassigned_nahrungssammler -= 1
                return True
        elif pool_name == 'unassigned_holz':
            if self.game.unassigned_holzsammler > 0:
                self.game.unassigned_holzsammler -= 1
                return True
        elif pool_name == 'unassigned_stein':
            if self.game.unassigned_steinsammler > 0:
                self.game.unassigned_steinsammler -= 1
                return True
        elif pool_name == 'unassigned_forscher':
            if self.game.unassigned_forscher > 0:
                self.game.unassigned_forscher -= 1
                return True
        elif pool_name == 'forscher':
            if self.game.forscher > 0:
                self.game.forscher -= 1
                return True
        elif pool_name == 'jaeger':
            if self.game.jaeger > 0:
                self.game.jaeger -= 1
                return True
        return False

    # --------------------------------------------------------------------------
    
    def update_recovery(self, tick_rate_s):
        """Verarbeitet die Heilung von Kranken und Verletzten."""
        
        # 1. Kranke heilen
        genesen_liste = []
        for person in self.game.kranke_liste:
            person['zeit_verstrichen'] += tick_rate_s
            if person['zeit_verstrichen'] >= person['dauer']:
                genesen_liste.append(person)
        
        for person in genesen_liste:
            self.game.kranke_liste.remove(person)
            self.game.kranke_mitglieder -= 1
            self._return_worker_to_pool(person.get('pool_herkunft', 'frei'))
            self.ui_manager.add_to_log("Ein Stammesmitglied ist genesen.")
            
        # 2. Verletzte heilen
        geheilt_liste = []
        for person in self.game.verletzte_liste:
            person['zeit_verstrichen'] += tick_rate_s
            if person['zeit_verstrichen'] >= person['dauer']:
                geheilt_liste.append(person)
        
        for person in geheilt_liste:
            self.game.verletzte_liste.remove(person)
            self.game.verletzte_mitglieder -= 1
            self._return_worker_to_pool(person.get('pool_herkunft', 'frei'))
            self.ui_manager.add_to_log("Ein Stammesmitglied ist von seinen Verletzungen genesen.")

    def update_hunger_status(self, tick_rate_s):
        """Berechnet Verbrauch, Verderb und prüft auf Tod (game_loop)."""
        
        # 1. Statischer Verbrauch 
        v_frei_sec = self.game.stammesmitglieder_frei * const.NAHRUNG_VERBRAUCH_STAMM_SEC
        v_kinder_sec = self.game.kinder_total * const.NAHRUNG_VERBRAUCH_KIND_SEC
        v_jaeger_sec = self.game.jaeger * const.NAHRUNG_VERBRAUCH_JAEGER_SEC
        
        # Forscher
        v_forscher_aktiv_sec = self.game.forscher * const.NAHRUNG_VERBRAUCH_FORSCHER_AKTIV_SEC
        v_forscher_untatig_sec = self.game.unassigned_forscher * const.NAHRUNG_VERBRAUCH_FORSCHER_UNTATIG_SEC
        v_forscher_total_sec = v_forscher_aktiv_sec + v_forscher_untatig_sec 
        
        # Sammler (inaktiv)
        v_sammler_inaktiv_sec = (
            (self.game.unassigned_nahrungssammler + 
             self.game.unassigned_holzsammler + 
             self.game.unassigned_steinsammler) * const.NAHRUNG_VERBRAUCH_SAMMLER_INAKTIV_SEC
        )
        
        # 2. Dynamischer Verbrauch (Aktive Sammler)
        v_sammler_aktiv_sec = 0
        for group in self.game.worker_groups:
            v_sammler_aktiv_sec += group.current_nahrung_verbrauch_sec
            
        # 3. Dynamischer Verbrauch (Gebäude)
        v_gebaeude_sec = self.game.building_manager.get_total_nahrungsverbrauch_sec()
        
        # 4. Verbrauch durch Kranke/Verletzte
        v_krank_sec = self.game.kranke_mitglieder * const.KRANKE_NAHRUNGS_VERBRAUCH_SEC
        v_verletzt_sec = self.game.verletzte_mitglieder * const.VERLETZTE_NAHRUNGS_VERBRAUCH_SEC

        # 5. Verderb
        v_verderb_sec = 0
        if self.game.nahrung > 0:
            v_verderb_sec = self.game.nahrung * const.NAHRUNG_VERDERB_RATE_PROZENT_SEC
            
        total_verbrauch_stamm_sec = (
            v_frei_sec + v_kinder_sec + v_jaeger_sec +
            v_forscher_total_sec + 
            v_sammler_inaktiv_sec + v_sammler_aktiv_sec + v_gebaeude_sec +
            v_krank_sec + v_verletzt_sec
        )
        
        # 6. Malus durch Parasiten
        parasiten_malus_faktor = 1.0 + ((const.PARASITEN_NAHRUNGS_MALUS - 1.0) * (self.game.parasiten_befall_percent / 100.0))
        total_verbrauch_stamm_sec *= parasiten_malus_faktor

        # 7. Statistik
        current_passiv_prod = self.game.stats_manager.nahrung_verbrauch_stats.get('produktion_passiv', 0)
        
        self.game.stats_manager.nahrung_verbrauch_stats = {
            'frei': v_frei_sec,
            'kinder': v_kinder_sec,
            'forscher': v_forscher_total_sec, 
            'forscher_aktiv': v_forscher_aktiv_sec, 
            'forscher_untatig': v_forscher_untatig_sec,
            'jaeger': v_jaeger_sec,
            'sammler_inaktiv': v_sammler_inaktiv_sec,
            'sammler_aktiv': v_sammler_aktiv_sec,
            'gebaeude': v_gebaeude_sec,
            'verderb': v_verderb_sec,
            'total_verbrauch_stamm': total_verbrauch_stamm_sec,
            'kranke': v_krank_sec,
            'verletzte': v_verletzt_sec,
            'produktion_passiv': current_passiv_prod 
        }

        # 8. Ernährung (%) berechnen
        puffer_bedarf_sec = total_verbrauch_stamm_sec * (const.SECONDS_PER_GAME_DAY * const.ERN_NAHRUNGS_PUFFER_TAGE)
        if puffer_bedarf_sec <= 0.001: 
            self.game.ernaehrung_percent = 100.0
        else:
            self.game.ernaehrung_percent = min(100.0, (max(0, self.game.nahrung) / puffer_bedarf_sec) * 100.0)

        # 9. Gesamtverbrauch
        gesamt_verbrauch_sec = total_verbrauch_stamm_sec + v_verderb_sec
        verbrauch_tick = gesamt_verbrauch_sec * tick_rate_s

        # 10. Nahrung reduzieren
        self.game.nahrung -= verbrauch_tick

        # 11. Hunger / Tod
        if self.game.nahrung <= -const.HUNGER_TOD_SCHWELLE:
            self._toete_zufaelliges_mitglied()
            self.game.nahrung = 0.0
            
        # 12. Game Over
        if self.game.get_total_stammesmitglieder_gesamt() == 0:
            self.game._trigger_game_over("Alle Stammesmitglieder sind gestorben.")

    def update_passives_sammeln(self, tick_rate_s):
        """Passives Sammeln im Lager (game_loop)."""
        
        potenzial_tick = (self.game.unassigned_nahrungssammler * const.NAHRUNG_PASSIV_SAMMELRATE_PRO_SAMMLER_SEC * tick_rate_s)
        verfuegbar = self.game.lager_tile_data.current_fruchtbestand
        echte_produktion_tick = min(potenzial_tick, verfuegbar)
        
        if echte_produktion_tick > 0:
            self.game.nahrung += echte_produktion_tick
            self.game.lager_tile_data.current_fruchtbestand -= echte_produktion_tick
            
        # Statistik aktualisieren
        self.game.stats_manager.nahrung_verbrauch_stats['produktion_passiv'] = (echte_produktion_tick / tick_rate_s 
                                                                                if tick_rate_s > 0 else 0)

    def update_geburten(self, tick_rate_s):
        if self.game.nahrung <= 0:
            return

        erwachsene = self.game.get_total_stammesmitglieder_erwachsen()
        # Kranke/Verletzte zählen nicht zu "Paaren"
        gesunde_erwachsene = erwachsene - self.game.kranke_mitglieder - self.game.verletzte_mitglieder
        
        paare = math.floor(gesunde_erwachsene / 2)
        if paare <= 0:
            return

        chance_pro_sec = (const.GEBURTENRATE_PRO_TAG_PRO_ZWEI_ERWACHSENE / const.SECONDS_PER_GAME_DAY)
        # Bonus durch Zusammenhalt
        zusammenhalt_bonus = 0.5 + (self.game.sozialer_zusammenhalt_percent / 200.0) # 50% bis 100% Rate
        chance_pro_sec *= zusammenhalt_bonus
        
        chance_diesen_tick = (chance_pro_sec * paare) * tick_rate_s
        
        if random.random() < chance_diesen_tick:
            self.game.kinder_total += 1
            self.game.kinder_wachstum.append({'zeit_verstrichen': 0.0})
            self.ui_manager.add_to_log("Ein Kind wurde geboren!", 'INFO')

    def update_kinder(self, tick_rate_s):
        erwachsen_geworden = []
        for kind in self.game.kinder_wachstum:
            kind['zeit_verstrichen'] += tick_rate_s
            if kind['zeit_verstrichen'] >= const.WACHSTUMSDAUER_KIND_SEC:
                erwachsen_geworden.append(kind)

        for kind in erwachsen_geworden:
            self.game.kinder_wachstum.remove(kind)
            self.game.kinder_total -= 1
            self.game.stammesmitglieder_frei += 1
            self.ui_manager.add_to_log("Ein Kind ist erwachsen geworden und schließt sich dem Stamm an.", 'INFO')

    # --------------------------------------------------------------------------
    # --- Interne Helfer ---
    # --------------------------------------------------------------------------

    def _return_worker_to_pool(self, pool_herkunft):
        """Nimmt einen 'pool_herkunft'-String und inkrementiert den korrekten Zähler im Spiel."""
        if pool_herkunft == 'kind':
             self.game.kinder_total += 1
             # Kind fängt Wachstum von vorne an
             self.game.kinder_wachstum.append({'zeit_verstrichen': 0.0})
        elif pool_herkunft == 'frei':
            self.game.stammesmitglieder_frei += 1
        elif pool_herkunft == 'unassigned_nahrung':
            self.game.unassigned_nahrungssammler += 1
        elif pool_herkunft == 'unassigned_holz':
            self.game.unassigned_holzsammler += 1
        elif pool_herkunft == 'unassigned_stein':
            self.game.unassigned_steinsammler += 1
        elif pool_herkunft == 'unassigned_forscher':
            self.game.unassigned_forscher += 1
        elif pool_herkunft == 'forscher':
            self.game.forscher += 1
        elif pool_herkunft == 'jaeger':
            self.game.jaeger += 1
        else:
            # Fallback
            self.game.stammesmitglieder_frei += 1

    def _trigger_krankheit_oder_verletzung(self, status_typ, dauer, log_nachricht):
        """Wählt ein gesundes Mitglied aus und macht es krank/verletzt (Globaler Aufruf für Krankheit)."""
        
        opfer_pool = self._waehle_opfer_pool_fuer_status()
        if opfer_pool is None:
            return 
            
        # Entfernen mittels Helper
        self._remove_from_pool(opfer_pool)
        
        neuer_eintrag = {
            'zeit_verstrichen': 0.0,
            'dauer': dauer,
            'pool_herkunft': opfer_pool 
        }
        
        if status_typ == 'krank':
            self.game.kranke_mitglieder += 1
            self.game.kranke_liste.append(neuer_eintrag)
        elif status_typ == 'verletzt':
            self.game.verletzte_mitglieder += 1
            self.game.verletzte_liste.append(neuer_eintrag)

        self.ui_manager.add_to_log(log_nachricht, 'HUNGER')

    def _waehle_opfer_pool_fuer_status(self):
        """Findet einen Pool mit gesunden Erwachsenen (nicht Kinder, nicht Gruppen, nicht Gebäude)."""
        pools = []
        if self.game.stammesmitglieder_frei > 0: pools.append('frei')
        if self.game.unassigned_nahrungssammler > 0: pools.append('unassigned_nahrung')
        if self.game.unassigned_holzsammler > 0: pools.append('unassigned_holz')
        if self.game.unassigned_steinsammler > 0: pools.append('unassigned_stein')
        if self.game.unassigned_forscher > 0: pools.append('unassigned_forscher')
        if self.game.forscher > 0: pools.append('forscher')
        if self.game.jaeger > 0: pools.append('jaeger')
        
        if not pools:
            return None
        return random.choice(pools)

    def _toete_zufaelliges_mitglied(self):
        """Wählt zufällig ein Stammesmitglied (alle Pools) und entfernt es."""
        if self.game.game_over: return

        pools = []
        if self.game.kinder_total > 0:
            pools.extend(['kind'] * 3) 
        if self.game.stammesmitglieder_frei > 0:
            pools.extend(['frei'] * 2)
            
        if self.game.kranke_mitglieder > 0:
            pools.extend(['krank'] * 5) 
        if self.game.verletzte_mitglieder > 0:
            pools.extend(['verletzt'] * 3)
            
        if self.game.unassigned_nahrungssammler > 0: pools.append('unassigned_nahrung')
        if self.game.unassigned_holzsammler > 0: pools.append('unassigned_holz')
        if self.game.unassigned_steinsammler > 0: pools.append('unassigned_stein')
        if self.game.unassigned_forscher > 0: pools.append('unassigned_forscher')
        
        if self.game.forscher > 0: pools.append('forscher')
        if self.game.jaeger > 0: pools.append('jaeger')
        
        for i, group in enumerate(self.game.worker_groups):
            if group.worker_count > 0:
                pools.append(f'group_{i}')
                
        building_workers = self.game.building_manager.get_all_assigned_workers_by_building()
        for building_id, count in building_workers.items():
            if count > 0:
                pools.extend([f'building_{building_id}'] * count)

        if not pools:
            return 

        wahl = random.choice(pools)
        log_msg = "Eine Person ist verhungert"

        if wahl == 'kind':
            self.game.kinder_total -= 1
            if self.game.kinder_wachstum:
                self.game.kinder_wachstum.pop(0)
            log_msg = "Ein Kind ist verhungert."
        elif wahl == 'frei':
            self.game.stammesmitglieder_frei -= 1
            log_msg = "Ein Stammesmitglied ist verhungert."
        elif wahl == 'krank':
            self.game.kranke_mitglieder -= 1
            if self.game.kranke_liste: self.game.kranke_liste.pop(0)
            log_msg = "Ein krankes Stammesmitglied ist gestorben."
        elif wahl == 'verletzt':
            self.game.verletzte_mitglieder -= 1
            if self.game.verletzte_liste: self.game.verletzte_liste.pop(0)
            log_msg = "Ein verletztes Stammesmitglied ist gestorben."
        elif wahl == 'unassigned_nahrung':
            self.game.unassigned_nahrungssammler -= 1
            log_msg = "Ein untätiger Nahrungssammler ist verhungert."
        elif wahl == 'unassigned_holz':
            self.game.unassigned_holzsammler -= 1
            log_msg = "Ein untätiger Holzsammler ist verhungert."
        elif wahl == 'unassigned_stein':
            self.game.unassigned_steinsammler -= 1
            log_msg = "Ein untätiger Steinsammler ist verhungert."
        elif wahl == 'unassigned_forscher':
            self.game.unassigned_forscher -= 1
            log_msg = "Ein untätiger Forscher ist verhungert."
        elif wahl == 'forscher':
            self.game.forscher -= 1
            log_msg = "Ein Forscher ist verhungert."
        elif wahl == 'jaeger':
            self.game.jaeger -= 1
            log_msg = "Ein Jäger ist verhungert."
        elif wahl.startswith('group_'):
            group_index = int(wahl.split('_')[1])
            if group_index < len(self.game.worker_groups):
                group = self.game.worker_groups[group_index]
                group.worker_count -= 1
                log_msg = f"Ein Arbeiter der {group.resource_type}-Gruppe ist verhungert."
                if group.worker_count <= 0:
                    self.game.worker_groups.pop(group_index)
                    log_msg += " Die Gruppe hat sich aufgelöst."
        elif wahl.startswith('building_'):
            building_id = wahl.split('_')[1]
            removed = self.game.building_manager.remove_worker(building_id)
            if removed:
                log_msg = f"Ein Arbeiter im Gebäude '{building_id}' ist verhungert."
            else:
                if self.game.stammesmitglieder_frei > 0:
                    self.game.stammesmitglieder_frei -= 1
                elif self.game.kinder_total > 0:
                     self.game.kinder_total -= 1
                     if self.game.kinder_wachstum: self.game.kinder_wachstum.pop(0)

        self.ui_manager.add_to_log(log_msg, 'HUNGER')
        
        self.game.sozialer_zusammenhalt_percent = max(0.0, self.game.sozialer_zusammenhalt_percent - const.ZUSAMMENHALT_VERLUST_TOD)
