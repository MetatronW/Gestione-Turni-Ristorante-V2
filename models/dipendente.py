"""
Model Dipendente 
Gestione Turni Ristorante
"""
from connection import execute_query
from mysql.connector import Error

class Dipendente:
    """Gestisce operazioni CRUD sulla tabella dipendenti"""
    
    @staticmethod
    def get_by_id(id_dipendente):
        """Ottiene dipendente per ID """
        try:
            query = """
                SELECT d.*, u.nome, u.cognome, u.email, u.ruolo_sistema
                FROM dipendenti d
                INNER JOIN users u ON d.id_user = u.id_user
                WHERE d.id_dipendente = %s
            """
            result = execute_query(query, (id_dipendente,), fetch=True)
            return result[0] if result else None
        except Error:
            return None
    
    @staticmethod
    def get_by_user_id(id_user):
        """Ottiene dipendente per ID user """
        try:
            query = """
                SELECT d.*, u.nome, u.cognome, u.email
                FROM dipendenti d
                INNER JOIN users u ON d.id_user = u.id_user
                WHERE d.id_user = %s
            """
            result = execute_query(query, (id_user,), fetch=True)
            return result[0] if result else None
        except Error:
            return None
    
    @staticmethod
    def get_all(attivi_only=True):
        """Ottiene tutti i dipendenti """
        try:
            query = """
                SELECT d.*, u.nome, u.cognome, u.email, u.ruolo_sistema
                FROM dipendenti d
                INNER JOIN users u ON d.id_user = u.id_user
            """
            
            if attivi_only:
                query += " WHERE d.attivo = TRUE"
            
            query += " ORDER BY u.cognome, u.nome"
            return execute_query(query, fetch=True)
        except Error:
            return []
    
    @staticmethod
    def create(id_user, ruolo_lavoro, telefono=None, ore_settimanali_contratto=40, data_assunzione=None):
        """Crea nuovo dipendente """
        try:
            query = """
                INSERT INTO dipendenti 
                (id_user, ruolo_lavoro, telefono, ore_settimanali_contratto, data_assunzione)
                VALUES (%s, %s, %s, %s, %s)
            """
            return execute_query(query, (id_user, ruolo_lavoro, telefono, ore_settimanali_contratto, data_assunzione), commit=True)
        except Error:
            return None
    
    @staticmethod
    def update(id_dipendente, ruolo_lavoro=None, telefono=None, ore_settimanali_contratto=None, attivo=None):
        """Aggiorna dipendente """
        try:
            updates = []
            params = []
            
            if ruolo_lavoro: 
                updates.append("ruolo_lavoro = %s")
                params.append(ruolo_lavoro)
            if telefono is not None: 
                updates.append("telefono = %s")
                params.append(telefono)
            if ore_settimanali_contratto: 
                updates.append("ore_settimanali_contratto = %s")
                params.append(ore_settimanali_contratto)
            if attivo is not None: 
                updates.append("attivo = %s")
                params.append(attivo)
            
            if not updates:
                return True
            
            params.append(id_dipendente)
            query = f"UPDATE dipendenti SET {', '.join(updates)} WHERE id_dipendente = %s"
            execute_query(query, tuple(params), commit=True)
            return True
        except Error:
            return False
    
    @staticmethod
    def delete(id_dipendente):
        """Elimina dipendente """
        try:
            query = "DELETE FROM dipendenti WHERE id_dipendente = %s"
            execute_query(query, (id_dipendente,), commit=True)
            return True
        except Error:
            return False
    
    @staticmethod
    def get_ruoli_lavoro():
        """Lista ruoli disponibili - ESSENZIALE per form"""
        return ['Cuoco', 'Cameriere', 'Barista', 'Lavapiatti']