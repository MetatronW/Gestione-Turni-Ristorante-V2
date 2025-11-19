"""
Model Turno 
Gestione Turni Ristorante
"""
from connection import execute_query
from mysql.connector import Error
from config import Config
from datetime import timedelta

class Turno:
    """Gestisce operazioni CRUD sulla tabella turni e calcolo ore"""
    
    @staticmethod
    def get_ore_fascia(fascia_oraria):
        """Ore per fascia """
        return Config.FASCE_ORARIE.get(fascia_oraria, 0)
    
    @staticmethod
    def get_by_id(id_turno):
        """Ottiene turno per ID """
        try:
            query = """
                SELECT t.*, d.id_user, u.nome, u.cognome, d.ruolo_lavoro
                FROM turni t
                INNER JOIN dipendenti d ON t.id_dipendente = d.id_dipendente
                INNER JOIN users u ON d.id_user = u.id_user
                WHERE t.id_turno = %s
            """
            result = execute_query(query, (id_turno,), fetch=True)
            return result[0] if result else None
        except Error:
            return None
    
    @staticmethod
    def get_by_settimana(data_inizio, data_fine, id_dipendente=None):
        """Ottiene turni settimana - ESSENZIALE per dashboard"""
        try:
            query = """
                SELECT t.*, d.id_user, u.nome, u.cognome, d.ruolo_lavoro
                FROM turni t
                INNER JOIN dipendenti d ON t.id_dipendente = d.id_dipendente
                INNER JOIN users u ON d.id_user = u.id_user
                WHERE t.data_turno BETWEEN %s AND %s
            """
            params = [data_inizio, data_fine]
            
            if id_dipendente:
                query += " AND t.id_dipendente = %s"
                params.append(id_dipendente)
            
            query += " ORDER BY t.data_turno, d.ruolo_lavoro, u.cognome"
            return execute_query(query, tuple(params), fetch=True)
        except Error:
            return []
    
    @staticmethod
    def create(data_turno, fascia_oraria, id_dipendente, note=None):
        """Crea turno con validazioni """
        try:
            # Validazione fascia 12-24 esclusiva
            if fascia_oraria == '12-24':
                query_check = "SELECT COUNT(*) as count FROM turni WHERE id_dipendente = %s AND data_turno = %s"
                result = execute_query(query_check, (id_dipendente, data_turno), fetch=True)
                if result and result[0]['count'] > 0:
                    raise ValueError("Fascia 12-24 esclusiva")
            
            # Check se esiste già turno 12-24
            if fascia_oraria in ['12-15', '19-24']:
                query_check = "SELECT COUNT(*) as count FROM turni WHERE id_dipendente = %s AND data_turno = %s AND fascia_oraria = '12-24'"
                result = execute_query(query_check, (id_dipendente, data_turno), fetch=True)
                if result and result[0]['count'] > 0:
                    raise ValueError("Esiste già turno 12-24")
            
            # Check ferie
            from models.disponibilita import Disponibilita
            if Disponibilita.check_in_ferie(id_dipendente, data_turno):
                raise ValueError("Dipendente in ferie")
            
            query = "INSERT INTO turni (data_turno, fascia_oraria, id_dipendente, note) VALUES (%s, %s, %s, %s)"
            return execute_query(query, (data_turno, fascia_oraria, id_dipendente, note), commit=True)
            
        except (Error, ValueError) as e:
            print(f"Errore creazione turno: {e}")
            raise
    
    @staticmethod
    def create_batch(turni_data):
        """Batch insert turni """
        successi = 0
        errori = []
        
        for data_turno, fascia_oraria, id_dipendente, note in turni_data:
            try:
                Turno.create(data_turno, fascia_oraria, id_dipendente, note)
                successi += 1
            except Exception as e:
                errori.append({'data': data_turno, 'dipendente_id': id_dipendente, 'errore': str(e)})
        
        return successi, errori
    
    @staticmethod
    def update(id_turno, fascia_oraria=None, note=None):
        """Aggiorna turno """
        try:
            updates = []
            params = []
            
            if fascia_oraria:
                # Validazioni fascia 12-24
                turno = Turno.get_by_id(id_turno)
                if not turno:
                    return False
                
                if fascia_oraria == '12-24':
                    query_check = """
                        SELECT COUNT(*) as count FROM turni
                        WHERE id_dipendente = %s AND data_turno = %s AND id_turno != %s
                    """
                    result = execute_query(query_check, (turno['id_dipendente'], turno['data_turno'], id_turno), fetch=True)
                    if result and result[0]['count'] > 0:
                        raise ValueError("Fascia 12-24 esclusiva")
                
                updates.append("fascia_oraria = %s")
                params.append(fascia_oraria)
            
            if note is not None:
                updates.append("note = %s")
                params.append(note)
            
            if not updates:
                return True
            
            params.append(id_turno)
            query = f"UPDATE turni SET {', '.join(updates)} WHERE id_turno = %s"
            execute_query(query, tuple(params), commit=True)
            return True
            
        except (Error, ValueError) as e:
            print(f"Errore update turno: {e}")
            raise
    
    @staticmethod
    def delete(id_turno):
        """Elimina turno """
        try:
            query = "DELETE FROM turni WHERE id_turno = %s"
            execute_query(query, (id_turno,), commit=True)
            return True
        except Error:
            return False
    
    @staticmethod
    def calcola_ore_dipendente(id_dipendente, data_inizio, data_fine):
        """
        Calcola ore lavorate - CORE FEATURE ESSENZIALE
        Include breakdown giornaliero dettagliato
        """
        try:
            # Ore da turni
            turni = Turno.get_by_settimana(data_inizio, data_fine, id_dipendente)
            ore_turni = sum(Turno.get_ore_fascia(t['fascia_oraria']) for t in turni)
            
            # Ore extra (aggregato)
            from models.ore_extra import OreExtra
            query = """
                SELECT tipo, SUM(ore) as totale
                FROM ore_extra
                WHERE id_dipendente = %s AND data_riferimento BETWEEN %s AND %s
                GROUP BY tipo
            """
            ore_extra_data = execute_query(query, (id_dipendente, data_inizio, data_fine), fetch=True)
            
            ore_straordinari = 0
            ore_assenze = 0
            ore_recupero = 0
            
            for oe in ore_extra_data:
                if oe['tipo'] == 'straordinario':
                    ore_straordinari = float(oe['totale'])
                elif oe['tipo'] == 'assenza':
                    ore_assenze = float(oe['totale'])
                elif oe['tipo'] == 'recupero':
                    ore_recupero = float(oe['totale'])
            
            # Giorni ferie
            from models.disponibilita import Disponibilita
            giorni_ferie = Disponibilita.conta_giorni_ferie(id_dipendente, data_inizio, data_fine)
            
            #  Contratto
            from models.dipendente import Dipendente
            dipendente = Dipendente.get_by_id(id_dipendente)
            ore_contratto_base = dipendente['ore_settimanali_contratto'] if dipendente else 40
            ore_contratto_effettivo = ore_contratto_base - (giorni_ferie * Config.ORE_GIORNALIERE_STANDARD)
            
            # Totali
            ore_totali = ore_turni + ore_straordinari + ore_assenze + ore_recupero
            differenza = ore_totali - ore_contratto_effettivo
            
            #  Dettaglio giornaliero (per modal breakdown)
            ore_extra_full = OreExtra.get_by_dipendente_periodo(id_dipendente, data_inizio, data_fine)
            
            dettaglio_giorni = []
            current_date = data_inizio
            
            while current_date <= data_fine:
                # Turni giorno
                turni_giorno = [t for t in turni if t['data_turno'] == current_date]
                ore_giorno = sum(Turno.get_ore_fascia(t['fascia_oraria']) for t in turni_giorno)
                
                # Ore extra giorno
                ore_extra_giorno = [oe for oe in ore_extra_full if oe['data_riferimento'] == current_date]
                ore_extra_tot = sum(float(oe['ore']) for oe in ore_extra_giorno)
                
                # Check ferie
                in_ferie = Disponibilita.check_in_ferie(id_dipendente, current_date)
                
                dettaglio_giorni.append({
                    'data': current_date,
                    'ore_turni': ore_giorno,
                    'ore_extra': ore_extra_tot,
                    'totale': ore_giorno + ore_extra_tot,
                    'in_ferie': in_ferie
                })
                
                current_date += timedelta(days=1)
            
            return {
                'ore_turni': ore_turni,
                'ore_straordinari': ore_straordinari,
                'ore_assenze': ore_assenze,
                'ore_recupero': ore_recupero,
                'ore_totali': ore_totali,
                'ore_contratto_base': ore_contratto_base,
                'ore_contratto_effettivo': ore_contratto_effettivo,
                'differenza': differenza,
                'giorni_ferie': giorni_ferie,
                'dettaglio_giorni': dettaglio_giorni
            }
            
        except Error:
            return None
    
    @staticmethod
    def get_fasce_disponibili():
        """Lista fasce - ESSENZIALE per form"""
        return list(Config.FASCE_ORARIE.keys())