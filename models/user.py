"""
Model User
Gestione Turni Ristorante
"""
from connection import execute_query
from mysql.connector import Error
import hashlib

class User:
    """Gestisce operazioni CRUD sulla tabella users"""
    
    @staticmethod
    def hash_password(password):
        """Genera hash SHA-256 della password"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def authenticate(email, password):
        """Autentica utente - ESSENZIALE per login"""
        try:
            password_hash = User.hash_password(password)
            
            query = """
                SELECT u.*, d.id_dipendente, d.ruolo_lavoro
                FROM users u
                LEFT JOIN dipendenti d ON u.id_user = d.id_user
                WHERE u.email = %s AND u.password = %s
            """
            
            result = execute_query(query, (email, password_hash), fetch=True)
            return result[0] if result else None
            
        except Error as e:
            print(f"Errore autenticazione: {e}")
            return None
    
    @staticmethod
    def get_by_id(id_user):
        """Ottiene utente per ID - ESSENZIALE per sessione"""
        try:
            query = """
                SELECT u.*, d.id_dipendente, d.ruolo_lavoro, d.attivo
                FROM users u
                LEFT JOIN dipendenti d ON u.id_user = d.id_user
                WHERE u.id_user = %s
            """
            
            result = execute_query(query, (id_user,), fetch=True)
            return result[0] if result else None
            
        except Error as e:
            print(f"Errore get user: {e}")
            return None
    
    @staticmethod
    def get_by_email(email):
        """Ottiene utente per email - ESSENZIALE per validazione"""
        try:
            query = "SELECT * FROM users WHERE email = %s"
            result = execute_query(query, (email,), fetch=True)
            return result[0] if result else None
            
        except Error as e:
            return None
    
    @staticmethod
    def get_all():
        """Ottiene tutti gli utenti - ESSENZIALE per gestione dipendenti"""
        try:
            query = """
                SELECT u.*, d.id_dipendente, d.ruolo_lavoro, d.attivo
                FROM users u
                LEFT JOIN dipendenti d ON u.id_user = d.id_user
                ORDER BY u.ruolo_sistema, u.cognome
            """
            return execute_query(query, fetch=True)
        except Error:
            return []
    
    @staticmethod
    def create(nome, cognome, email, password, ruolo_sistema):
        """Crea nuovo utente """
        try:
            if User.get_by_email(email):
                return None  # Email già esistente
            
            password_hash = User.hash_password(password)
            
            query = """
                INSERT INTO users (nome, cognome, email, password, ruolo_sistema, primo_accesso)
                VALUES (%s, %s, %s, %s, %s, TRUE)
            """
            
            return execute_query(query, (nome, cognome, email, password_hash, ruolo_sistema), commit=True)
            
        except Error:
            return None
    
    @staticmethod
    def update(id_user, nome=None, cognome=None, email=None):
        """Aggiorna dati utente """
        try:
            updates = []
            params = []
            
            if nome: 
                updates.append("nome = %s")
                params.append(nome)
            if cognome: 
                updates.append("cognome = %s")
                params.append(cognome)
            if email:
                existing = User.get_by_email(email)
                if existing and existing['id_user'] != id_user:
                    return False
                updates.append("email = %s")
                params.append(email)
            
            if not updates:
                return True
            
            params.append(id_user)
            query = f"UPDATE users SET {', '.join(updates)} WHERE id_user = %s"
            execute_query(query, tuple(params), commit=True)
            return True
            
        except Error:
            return False
    
    @staticmethod
    def update_password(id_user, new_password):
        """Aggiorna password """
        try:
            password_hash = User.hash_password(new_password)
            query = "UPDATE users SET password = %s, primo_accesso = FALSE WHERE id_user = %s"
            execute_query(query, (password_hash, id_user), commit=True)
            return True
        except Error:
            return False
    
    @staticmethod
    def delete(id_user):
        """Elimina utente """
        try:
            query = "DELETE FROM users WHERE id_user = %s"
            execute_query(query, (id_user,), commit=True)
            return True
        except Error:
            return False