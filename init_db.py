"""
Inizializzazione database e dati di test
Gestione Turni Ristorante
"""
import mysql.connector
from mysql.connector import Error
from config import Config
from datetime import datetime, timedelta
import hashlib

def hash_password(password):
    """Genera hash SHA-256 della password"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_database():
    """Crea il database se non esiste"""
    try:
        # Connessione senza specificare database
        conn = mysql.connector.connect(
            host=Config.DB_CONFIG['host'],
            user=Config.DB_CONFIG['user'],
            password=Config.DB_CONFIG['password']
        )
        cursor = conn.cursor()
        
        # Crea database
        cursor.execute(f"""
            CREATE DATABASE IF NOT EXISTS {Config.DB_CONFIG['database']}
            DEFAULT CHARACTER SET utf8mb4 
            COLLATE utf8mb4_unicode_ci
        """)
        
        print(f"✓ Database '{Config.DB_CONFIG['database']}' creato/verificato")
        
        cursor.close()
        conn.close()
        return True
        
    except Error as e:
        print(f"✗ Errore creazione database: {e}")
        return False

def create_tables(conn):
    """Crea tutte le tabelle del sistema"""
    cursor = conn.cursor()
    
    tables = {
        'users': """
            CREATE TABLE IF NOT EXISTS users (
                id_user INT AUTO_INCREMENT PRIMARY KEY,
                nome VARCHAR(50) NOT NULL,
                cognome VARCHAR(50) NOT NULL,
                email VARCHAR(100) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                ruolo_sistema ENUM('admin', 'dipendente') NOT NULL,
                primo_accesso BOOLEAN DEFAULT TRUE,
                data_creazione TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                data_modifica TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        
        'dipendenti': """
            CREATE TABLE IF NOT EXISTS dipendenti (
                id_dipendente INT AUTO_INCREMENT PRIMARY KEY,
                id_user INT NOT NULL UNIQUE,
                ruolo_lavoro ENUM('Cuoco', 'Cameriere', 'Barista', 'Lavapiatti') NOT NULL,
                telefono VARCHAR(20),
                ore_settimanali_contratto INT DEFAULT 40,
                data_assunzione DATE,
                attivo BOOLEAN DEFAULT TRUE,
                FOREIGN KEY (id_user) REFERENCES users(id_user) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        
        'turni': """
            CREATE TABLE IF NOT EXISTS turni (
                id_turno INT AUTO_INCREMENT PRIMARY KEY,
                data_turno DATE NOT NULL,
                fascia_oraria ENUM('12-15', '19-24', '12-24') NOT NULL,
                id_dipendente INT NOT NULL,
                note TEXT,
                data_creazione TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                data_modifica TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (id_dipendente) REFERENCES dipendenti(id_dipendente) ON DELETE CASCADE,
                UNIQUE KEY uk_turno_unico (id_dipendente, data_turno, fascia_oraria)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        
        'disponibilita': """
            CREATE TABLE IF NOT EXISTS disponibilita (
                id_disponibilita INT AUTO_INCREMENT PRIMARY KEY,
                id_dipendente INT NOT NULL,
                data_inizio DATE NOT NULL,
                data_fine DATE NOT NULL,
                tipo ENUM('ferie', 'permesso', 'malattia', 'altro') NOT NULL,
                motivo TEXT,
                approvato BOOLEAN DEFAULT FALSE,
                data_richiesta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                data_approvazione TIMESTAMP NULL,
                FOREIGN KEY (id_dipendente) REFERENCES dipendenti(id_dipendente) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        
        'avvisi': """
            CREATE TABLE IF NOT EXISTS avvisi (
                id_avviso INT AUTO_INCREMENT PRIMARY KEY,
                titolo VARCHAR(200) NOT NULL,
                messaggio TEXT NOT NULL,
                priorita ENUM('bassa', 'normale', 'alta', 'urgente') DEFAULT 'normale',
                data_pubblicazione TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """,
        
        'ore_extra': """
            CREATE TABLE IF NOT EXISTS ore_extra (
                id_ore_extra INT AUTO_INCREMENT PRIMARY KEY,
                id_dipendente INT NOT NULL,
                data_riferimento DATE NOT NULL,
                tipo ENUM('straordinario', 'assenza', 'recupero') NOT NULL,
                ore DECIMAL(5,2) NOT NULL,
                motivo TEXT NOT NULL,
                data_inserimento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (id_dipendente) REFERENCES dipendenti(id_dipendente) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    }
    
    for table_name, create_sql in tables.items():
        try:
            cursor.execute(create_sql)
            print(f"✓ Tabella '{table_name}' creata/verificata")
        except Error as e:
            print(f"✗ Errore creazione tabella {table_name}: {e}")
            cursor.close()
            return False
    
    cursor.close()
    return True

def insert_test_data(conn):
    """Inserisce dati di test nel database"""
    cursor = conn.cursor()
    
    try:
        # 1. USERS (2 Admin + 4 Dipendenti)
        users_data = [
            # Admin
            ('Admin', 'Ristorante', 'admin@ristorante.com', hash_password('admin123'), 'admin', False),
            ('Responsabile', 'Turni', 'responsabile@ristorante.com', hash_password('resp123'), 'admin', False),
            # Dipendenti
            ('Mario', 'Rossi', 'mario.rossi@gmail.com', hash_password('mario123'), 'dipendente', True),
            ('Laura', 'Bianchi', 'laura.bianchi@gmail.com', hash_password('laura123'), 'dipendente', True),
            ('Paolo', 'Verdi', 'paolo.verdi@yahoo.it', hash_password('paolo123'), 'dipendente', True),
            ('Luca', 'Neri', 'luca.neri@libero.it', hash_password('luca123'), 'dipendente', True)
        ]
        
        cursor.executemany("""
            INSERT INTO users (nome, cognome, email, password, ruolo_sistema, primo_accesso)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, users_data)
        print(f"✓ Inseriti {cursor.rowcount} utenti")
        
        # 2. DIPENDENTI (solo per gli ultimi 4 users)
        dipendenti_data = [
            (3, 'Cuoco', '333-1234567', 40, '2023-01-15'),
            (4, 'Cameriere', '333-2345678', 40, '2023-02-01'),
            (5, 'Barista', '333-3456789', 40, '2023-03-10'),
            (6, 'Lavapiatti', '333-4567890', 32, '2023-04-20')
        ]
        
        cursor.executemany("""
            INSERT INTO dipendenti (id_user, ruolo_lavoro, telefono, ore_settimanali_contratto, data_assunzione)
            VALUES (%s, %s, %s, %s, %s)
        """, dipendenti_data)
        print(f"✓ Inseriti {cursor.rowcount} dipendenti")
        
        # 3. TURNI (Settimana corrente - esempio)
        oggi = datetime.now().date()
        lunedi = oggi - timedelta(days=oggi.weekday())  # Lunedì di questa settimana
        
        turni_data = []
        # Mario (Cuoco) - Turni variati
        turni_data.extend([
            (lunedi, '12-15', 1), (lunedi, '19-24', 1),
            (lunedi + timedelta(1), '12-24', 1),
            (lunedi + timedelta(3), '19-24', 1),
            (lunedi + timedelta(4), '12-15', 1), (lunedi + timedelta(4), '19-24', 1),
            (lunedi + timedelta(5), '12-24', 1)
        ])
        
        # Laura (Cameriera) - Turni sera prevalenti
        turni_data.extend([
            (lunedi, '19-24', 2),
            (lunedi + timedelta(1), '19-24', 2),
            (lunedi + timedelta(3), '12-15', 2), (lunedi + timedelta(3), '19-24', 2),
            (lunedi + timedelta(4), '19-24', 2),
            (lunedi + timedelta(5), '12-24', 2)
        ])
        
        cursor.executemany("""
            INSERT INTO turni (data_turno, fascia_oraria, id_dipendente)
            VALUES (%s, %s, %s)
        """, turni_data)
        print(f"✓ Inseriti {cursor.rowcount} turni")
        
        # 4. DISPONIBILITA (Ferie esempio)
        disponibilita_data = [
            (1, lunedi + timedelta(2), lunedi + timedelta(2), 'ferie', 'Giorno personale', True, datetime.now()),
            (3, lunedi + timedelta(10), lunedi + timedelta(14), 'ferie', 'Settimana vacanza', False, None)
        ]
        
        cursor.executemany("""
            INSERT INTO disponibilita (id_dipendente, data_inizio, data_fine, tipo, motivo, approvato, data_approvazione)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, disponibilita_data)
        print(f"✓ Inserite {cursor.rowcount} richieste disponibilità")
        
        # 5. AVVISI (2 avvisi esempio)
        avvisi_data = [
            ('Chiusura straordinaria', 'Il ristorante resterà chiuso il 25 Dicembre', 'alta'),
            ('Nuovo menù', 'Da lunedì prossimo nuovo menù autunnale', 'normale')
        ]
        
        cursor.executemany("""
            INSERT INTO avvisi (titolo, messaggio, priorita)
            VALUES (%s, %s, %s)
        """, avvisi_data)
        print(f"✓ Inseriti {cursor.rowcount} avvisi")
        
        # 6. ORE_EXTRA (Esempio straordinari)
        ore_extra_data = [
            (1, lunedi + timedelta(5), 'straordinario', 2.5, 'Chiusura tardiva evento privato'),
            (2, lunedi + timedelta(1), 'assenza', -1.0, 'Uscita anticipata per visita medica')
        ]
        
        cursor.executemany("""
            INSERT INTO ore_extra (id_dipendente, data_riferimento, tipo, ore, motivo)
            VALUES (%s, %s, %s, %s, %s)
        """, ore_extra_data)
        print(f"✓ Inserite {cursor.rowcount} registrazioni ore extra")
        
        conn.commit()
        cursor.close()
        return True
        
    except Error as e:
        print(f"✗ Errore inserimento dati test: {e}")
        conn.rollback()
        cursor.close()
        return False

def initialize_database():
    """Funzione principale di inizializzazione"""
    print("INIZIALIZZAZIONE DATABASE - Gestione Turni Ristorante")
    
    # Step 1: Crea database
    if not create_database():
        return False
    
    # Step 2: Connessione al database
    try:
        conn = mysql.connector.connect(**Config.DB_CONFIG)
        print("✓ Connesso al database\n")
    except Error as e:
        print(f"✗ Errore connessione database: {e}")
        return False
    
    # Step 3: Crea tabelle
    print("Creazione tabelle...")
    if not create_tables(conn):
        conn.close()
        return False
    
    # Step 4: Inserisci dati test
    print("\nInserimento dati di test...")
    if not insert_test_data(conn):
        conn.close()
        return False
    
    conn.close()
    
    print(" INIZIALIZZAZIONE COMPLETATA CON SUCCESSO!")
    print("\nCredenziali di accesso:")
    print("  Admin:        admin@ristorante.com / admin123")
    print("  Responsabile: responsabile@ristorante.com / resp123")
    print("  Dipendente:   mario.rossi@gmail.com / mario123")
    
    return True

if __name__ == '__main__':
    initialize_database()