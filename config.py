"""
Configurazione applicazione Flask
Gestione Turni Ristorante
"""
import os

class Config:
    """Configurazione base applicazione"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production-2024'
    
    # Database MySQL
    DB_CONFIG = {
        'host': 'localhost',
        'user': 'root',
        'password': '',  # Cambia se hai password MySQL
        'database': 'gestione_turni_ristorante_db',
        'charset': 'utf8mb4',
        'collation': 'utf8mb4_unicode_ci'
    }
    
    # Sessioni
    PERMANENT_SESSION_LIFETIME = 3600 * 8  # 8 ore
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Upload (per future estensioni)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
    
    # Timezone
    TIMEZONE = 'Europe/Rome'
    
    # Fasce orarie e ore
    FASCE_ORARIE = {
        '12-15': 3,   # Pranzo
        '19-24': 5,   # Cena
        '12-24': 8    # Continuo (pausa 15-19 esclusa)
    }
    
    # Ore standard giornata lavorativa
    ORE_GIORNALIERE_STANDARD = 8
    
    # Mesi in cui mostrare alert ferie
    MESI_ALERT_FERIE = [12]  # Dicembre
    GIORNI_FERIE_ALERT_THRESHOLD = 10  # Alert se >10 giorni residui


class DevelopmentConfig(Config):
    """Configurazione sviluppo"""
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    """Configurazione produzione"""
    DEBUG = False
    TESTING = False
    # In produzione usa variabili d'ambiente
    SECRET_KEY = os.environ.get('SECRET_KEY')


# Configurazione attiva
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}