"""
Model Avviso 
Gestione Turni Ristorante
"""
from connection import execute_query
from mysql.connector import Error

class Avviso:
    """Gestisce operazioni CRUD sulla tabella avvisi"""
    
    @staticmethod
    def get_by_id(id_avviso):
        """Ottiene avviso per ID - ESSENZIALE"""
        try:
            query = "SELECT * FROM avvisi WHERE id_avviso = %s"
            result = execute_query(query, (id_avviso,), fetch=True)
            return result[0] if result else None
        except Error:
            return None
    
    @staticmethod
    def get_all(limit=50):
        """Ottiene tutti gli avvisi - ESSENZIALE"""
        try:
            query = f"SELECT * FROM avvisi ORDER BY data_pubblicazione DESC LIMIT {int(limit)}"
            return execute_query(query, fetch=True)
        except Error:
            return []
    
    @staticmethod
    def create(titolo, messaggio, priorita='normale'):
        """Crea avviso - ESSENZIALE"""
        try:
            priorita_valide = ['bassa', 'normale', 'alta', 'urgente']
            if priorita not in priorita_valide:
                raise ValueError(f"Priorità non valida")
            
            query = "INSERT INTO avvisi (titolo, messaggio, priorita) VALUES (%s, %s, %s)"
            return execute_query(query, (titolo, messaggio, priorita), commit=True)
        except (Error, ValueError) as e:
            print(f"Errore avviso: {e}")
            raise
    
    @staticmethod
    def update(id_avviso, titolo=None, messaggio=None, priorita=None):
        """Aggiorna avviso - ESSENZIALE"""
        try:
            updates = []
            params = []
            
            if titolo:
                updates.append("titolo = %s")
                params.append(titolo)
            if messaggio:
                updates.append("messaggio = %s")
                params.append(messaggio)
            if priorita:
                priorita_valide = ['bassa', 'normale', 'alta', 'urgente']
                if priorita not in priorita_valide:
                    raise ValueError("Priorità non valida")
                updates.append("priorita = %s")
                params.append(priorita)
            
            if not updates:
                return True
            
            params.append(id_avviso)
            query = f"UPDATE avvisi SET {', '.join(updates)} WHERE id_avviso = %s"
            execute_query(query, tuple(params), commit=True)
            return True
        except (Error, ValueError) as e:
            print(f"Errore update avviso: {e}")
            raise
    
    @staticmethod
    def delete(id_avviso):
        """Elimina avviso - ESSENZIALE"""
        try:
            query = "DELETE FROM avvisi WHERE id_avviso = %s"
            execute_query(query, (id_avviso,), commit=True)
            return True
        except Error:
            return False
    
    @staticmethod
    def count_by_priorita():
        ##Conta avvisi per priorità 
        try:
            query = "SELECT priorita, COUNT(*) as count FROM avvisi GROUP BY priorita"
            result = execute_query(query, fetch=True)
            
            counts = {'bassa': 0, 'normale': 0, 'alta': 0, 'urgente': 0}
            for row in result:
                counts[row['priorita']] = row['count']
            
            return counts
        except Error:
            return {'bassa': 0, 'normale': 0, 'alta': 0, 'urgente': 0}
    
    @staticmethod
    def get_priorita_disponibili():
        """Lista priorità - ESSENZIALE per form"""
        return ['bassa', 'normale', 'alta', 'urgente']