"""
Model Disponibilita 
Gestione Turni Ristorante
"""
from connection import execute_query
from mysql.connector import Error
from datetime import datetime

class Disponibilita:
    """Gestisce operazioni CRUD sulla tabella disponibilita"""
    
    @staticmethod
    def get_by_id(id_disponibilita):
        """Ottiene disponibilità per ID """
        try:
            query = """
                SELECT d.*, dip.id_user, u.nome, u.cognome, dip.ruolo_lavoro
                FROM disponibilita d
                INNER JOIN dipendenti dip ON d.id_dipendente = dip.id_dipendente
                INNER JOIN users u ON dip.id_user = u.id_user
                WHERE d.id_disponibilita = %s
            """
            result = execute_query(query, (id_disponibilita,), fetch=True)
            return result[0] if result else None
        except Error:
            return None
    
    @staticmethod
    def get_all(id_dipendente=None, approvate_only=False):
        """Ottiene disponibilità """
        try:
            query = """
                SELECT d.*, dip.id_user, u.nome, u.cognome, dip.ruolo_lavoro
                FROM disponibilita d
                INNER JOIN dipendenti dip ON d.id_dipendente = dip.id_dipendente
                INNER JOIN users u ON dip.id_user = u.id_user
                WHERE 1=1
            """
            params = []
            
            if id_dipendente:
                query += " AND d.id_dipendente = %s"
                params.append(id_dipendente)
            
            if approvate_only:
                query += " AND d.approvato = TRUE"
            
            query += " ORDER BY d.data_inizio DESC"
            return execute_query(query, tuple(params) if params else None, fetch=True)
        except Error:
            return []
    
    @staticmethod
    def get_pending():
        """Richieste in attesa - ESSENZIALE per admin"""
        try:
            query = """
                SELECT d.*, dip.id_user, u.nome, u.cognome, dip.ruolo_lavoro
                FROM disponibilita d
                INNER JOIN dipendenti dip ON d.id_dipendente = dip.id_dipendente
                INNER JOIN users u ON dip.id_user = u.id_user
                WHERE d.approvato = FALSE
                ORDER BY d.data_richiesta DESC
            """
            return execute_query(query, fetch=True)
        except Error:
            return []
    
    @staticmethod
    def create(id_dipendente, data_inizio, data_fine, tipo, motivo=None):
        """Crea richiesta """
        try:
            if data_inizio > data_fine:
                raise ValueError("Data inizio > data fine")
            
            query = """
                INSERT INTO disponibilita 
                (id_dipendente, data_inizio, data_fine, tipo, motivo, approvato)
                VALUES (%s, %s, %s, %s, %s, FALSE)
            """
            return execute_query(query, (id_dipendente, data_inizio, data_fine, tipo, motivo), commit=True)
        except (Error, ValueError) as e:
            print(f"Errore disponibilita: {e}")
            raise
    
    @staticmethod
    def approva(id_disponibilita, approva=True):
        """Approva/Rifiuta """
        try:
            if approva:
                query = "UPDATE disponibilita SET approvato = TRUE, data_approvazione = NOW() WHERE id_disponibilita = %s"
                execute_query(query, (id_disponibilita,), commit=True)
            else:
                Disponibilita.delete(id_disponibilita)
            return True
        except Error:
            return False
    
    @staticmethod
    def delete(id_disponibilita):
        """Elimina disponibilità """
        try:
            query = "DELETE FROM disponibilita WHERE id_disponibilita = %s"
            execute_query(query, (id_disponibilita,), commit=True)
            return True
        except Error:
            return False
    
    @staticmethod
    def check_in_ferie(id_dipendente, data):
        """Verifica se dipendente in ferie - ESSENZIALE per validazione turni"""
        try:
            query = """
                SELECT COUNT(*) as count
                FROM disponibilita
                WHERE id_dipendente = %s AND approvato = TRUE AND %s BETWEEN data_inizio AND data_fine
            """
            result = execute_query(query, (id_dipendente, data), fetch=True)
            return result[0]['count'] > 0 if result else False
        except Error:
            return False
    
    @staticmethod
    def conta_giorni_ferie(id_dipendente, data_inizio, data_fine):
        """Conta giorni ferie - ESSENZIALE per calcolo ore"""
        try:
            query = """
                SELECT data_inizio, data_fine
                FROM disponibilita
                WHERE id_dipendente = %s AND approvato = TRUE
                AND ((data_inizio BETWEEN %s AND %s) OR (data_fine BETWEEN %s AND %s) OR (data_inizio <= %s AND data_fine >= %s))
            """
            ferie = execute_query(query, (id_dipendente, data_inizio, data_fine, data_inizio, data_fine, data_inizio, data_fine), fetch=True)
            
            if not ferie:
                return 0
            
            giorni_totali = 0
            for periodo in ferie:
                inizio = max(periodo['data_inizio'], data_inizio)
                fine = min(periodo['data_fine'], data_fine)
                giorni = (fine - inizio).days + 1
                giorni_totali += giorni
            
            return giorni_totali
        except Error:
            return 0
    
    @staticmethod
    def check_ferie_scadenza(soglia_giorni=10):
        """Alert ferie in scadenza (dicembre) - OPZIONALE"""
        try:
            from config import Config
            
            if datetime.now().month not in Config.MESI_ALERT_FERIE:
                return []
            
            anno_corrente = datetime.now().year
            
            query = """
                SELECT 
                    d.id_dipendente, u.nome, u.cognome,
                    COALESCE(SUM(DATEDIFF(disp.data_fine, disp.data_inizio) + 1), 0) as giorni_goduti
                FROM dipendenti d
                INNER JOIN users u ON d.id_user = u.id_user
                LEFT JOIN disponibilita disp ON d.id_dipendente = disp.id_dipendente
                    AND disp.approvato = TRUE AND disp.tipo = 'ferie' AND YEAR(disp.data_inizio) = %s
                WHERE d.attivo = TRUE
                GROUP BY d.id_dipendente, u.nome, u.cognome
            """
            result = execute_query(query, (anno_corrente,), fetch=True)
            
            alert_list = []
            for dip in result:
                giorni_residui = 26 - dip['giorni_goduti']
                if giorni_residui > soglia_giorni:
                    alert_list.append({
                        'id_dipendente': dip['id_dipendente'],
                        'nome_completo': f"{dip['nome']} {dip['cognome']}",
                        'giorni_goduti': dip['giorni_goduti'],
                        'giorni_residui': giorni_residui
                    })
            
            return alert_list
        except Error:
            return []
    
    @staticmethod
    def get_tipi_disponibilita():
        """Lista tipi - ESSENZIALE per form"""
        return ['ferie', 'permesso', 'malattia', 'altro']