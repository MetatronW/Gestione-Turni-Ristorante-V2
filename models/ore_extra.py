"""
Model OreExtra 
Gestione Turni Ristorante
"""
from connection import execute_query
from mysql.connector import Error

class OreExtra:
    """Gestisce operazioni CRUD sulla tabella ore_extra"""
    
    @staticmethod
    def get_by_id(id_ore_extra):
        """Ottiene ore extra per ID """
        try:
            query = """
                SELECT oe.*, d.id_user, u.nome, u.cognome, d.ruolo_lavoro
                FROM ore_extra oe
                INNER JOIN dipendenti d ON oe.id_dipendente = d.id_dipendente
                INNER JOIN users u ON d.id_user = u.id_user
                WHERE oe.id_ore_extra = %s
            """
            result = execute_query(query, (id_ore_extra,), fetch=True)
            return result[0] if result else None
        except Error:
            return None
    
    @staticmethod
    def get_by_dipendente_periodo(id_dipendente, data_inizio, data_fine):
        """Ottiene ore extra periodo - ESSENZIALE per calcolo ore"""
        try:
            query = """
                SELECT * FROM ore_extra
                WHERE id_dipendente = %s AND data_riferimento BETWEEN %s AND %s
                ORDER BY data_riferimento, tipo
            """
            return execute_query(query, (id_dipendente, data_inizio, data_fine), fetch=True)
        except Error:
            return []
    
    @staticmethod
    def create(id_dipendente, data_riferimento, tipo, ore, motivo):
        """Crea ore extra """
        try:
            tipi_validi = ['straordinario', 'assenza', 'recupero']
            if tipo not in tipi_validi:
                raise ValueError("Tipo non valido")
            
            # Assenze sempre negative
            if tipo == 'assenza' and ore > 0:
                ore = -abs(ore)
            
            if ore == 0:
                raise ValueError("Ore non possono essere 0")
            
            query = """
                INSERT INTO ore_extra 
                (id_dipendente, data_riferimento, tipo, ore, motivo)
                VALUES (%s, %s, %s, %s, %s)
            """
            return execute_query(query, (id_dipendente, data_riferimento, tipo, ore, motivo), commit=True)
        except (Error, ValueError) as e:
            print(f"Errore ore_extra: {e}")
            raise
    
    @staticmethod
    def update(id_ore_extra, tipo=None, ore=None, motivo=None):
        """Aggiorna ore extra """
        try:
            updates = []
            params = []
            
            if tipo:
                tipi_validi = ['straordinario', 'assenza', 'recupero']
                if tipo not in tipi_validi:
                    raise ValueError("Tipo non valido")
                updates.append("tipo = %s")
                params.append(tipo)
            
            if ore is not None:
                if ore == 0:
                    raise ValueError("Ore non possono essere 0")
                updates.append("ore = %s")
                params.append(ore)
            
            if motivo:
                updates.append("motivo = %s")
                params.append(motivo)
            
            if not updates:
                return True
            
            params.append(id_ore_extra)
            query = f"UPDATE ore_extra SET {', '.join(updates)} WHERE id_ore_extra = %s"
            execute_query(query, tuple(params), commit=True)
            return True
        except (Error, ValueError) as e:
            print(f"Errore update ore_extra: {e}")
            raise
    
    @staticmethod
    def delete(id_ore_extra):
        """Elimina ore extra """
        try:
            query = "DELETE FROM ore_extra WHERE id_ore_extra = %s"
            execute_query(query, (id_ore_extra,), commit=True)
            return True
        except Error:
            return False
    
    @staticmethod
    def get_tipi_disponibili():
        """Lista tipi - ESSENZIALE per form"""
        return ['straordinario', 'assenza', 'recupero']