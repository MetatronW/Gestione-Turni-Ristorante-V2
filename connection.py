"""
Gestione connessione MySQL e pool connessioni
Gestione Turni Ristorante
"""
import mysql.connector
from mysql.connector import pooling, Error
from config import Config
import os

class DatabaseConnection:
    """Gestisce pool di connessioni MySQL"""
    
    _pool = None
    _initialized = False
    
    @classmethod
    def get_pool(cls):
        """Ottiene o crea il connection pool"""
        if cls._pool is None:
            try:
                cls._pool = pooling.MySQLConnectionPool(
                    pool_name="ristorante_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    **Config.DB_CONFIG
                )
                print("✓ Connection pool MySQL creato")
            except Error as e:
                print(f"✗ Errore creazione pool: {e}")
                raise
        return cls._pool
    
    @classmethod
    def get_connection(cls):
        """Ottiene una connessione dal pool"""
        try:
            pool = cls.get_pool()
            return pool.get_connection()
        except Error as e:
            print(f"✗ Errore ottenimento connessione: {e}")
            raise
    
    @classmethod
    def check_initialization(cls):
        """Verifica se il database è già stato inizializzato"""
        marker_file = '.db_initialized'
        return os.path.exists(marker_file)
    
    @classmethod
    def mark_initialized(cls):
        """Marca il database come inizializzato"""
        with open('.db_initialized', 'w') as f:
            from datetime import datetime
            f.write(f"Database inizializzato: {datetime.now()}\n")
    
    @classmethod
    def is_initialized(cls):
        """Verifica se database e tabelle esistono"""
        if cls._initialized:
            return True
            
        # Check marker file
        if cls.check_initialization():
            cls._initialized = True
            return True
        
        # Check effettivo database
        try:
            conn = cls.get_connection()
            cursor = conn.cursor()
            
            # Verifica esistenza tabella users
            cursor.execute("""
                SELECT COUNT(*) 
                FROM information_schema.tables 
                WHERE table_schema = %s 
                AND table_name = 'users'
            """, (Config.DB_CONFIG['database'],))
            
            result = cursor.fetchone()
            cursor.close()
            conn.close()
            
            if result and result[0] > 0:
                cls._initialized = True
                cls.mark_initialized()
                return True
                
        except Error:
            pass
        
        return False


def get_db_connection():
    """Helper function per ottenere connessione (backward compatibility)"""
    return DatabaseConnection.get_connection()


def execute_query(query, params=None, fetch=False, commit=False):
    """
    Esegue una query SQL
    
    Args:
        query: Query SQL da eseguire
        params: Parametri query (tuple/dict)
        fetch: Se True, ritorna risultati (fetchall)
        commit: Se True, fa commit (per INSERT/UPDATE/DELETE)
    
    Returns:
        - Se fetch=True: lista risultati
        - Se commit=True: lastrowid (per INSERT)
        - Altrimenti: True se successo
    """
    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute(query, params or ())
        
        if fetch:
            result = cursor.fetchall()
            return result
        
        if commit:
            conn.commit()
            return cursor.lastrowid if cursor.lastrowid else True
        
        return True
        
    except Error as e:
        if conn:
            conn.rollback()
        print(f"✗ Errore query: {e}")
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()


def execute_many(query, data_list, commit=True):
    """
    Esegue query multiple (batch insert)
    
    Args:
        query: Query SQL con placeholder
        data_list: Lista di tuple/dict con dati
        commit: Se True, fa commit
    
    Returns:
        Numero di righe inserite
    """
    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.executemany(query, data_list)
        
        if commit:
            conn.commit()
        
        return cursor.rowcount
        
    except Error as e:
        if conn:
            conn.rollback()
        print(f"✗ Errore batch query: {e}")
        raise
        
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()