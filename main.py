"""
Main Application - Gestione Turni Ristorante
Entry point Flask con auto-inizializzazione database
"""
from flask import Flask, redirect, url_for
from config import config
from connection import DatabaseConnection
import os

def create_app(config_name='development'):
    """Factory pattern per creazione app Flask"""
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Registra blueprints (controllers) - Import centralizzato
    from controllers import (
        auth_bp,
        dashboard_bp,
        turni_bp,
        dipendenti_bp,
        disponibilita_bp,
        avvisi_bp,
        profilo_bp
    )
    
    # Registra tutti i blueprint
    for bp in [auth_bp, dashboard_bp, turni_bp, dipendenti_bp, 
               disponibilita_bp, avvisi_bp, profilo_bp]:
        app.register_blueprint(bp)
    
    # Template filters
    @app.template_filter('format_date')
    def format_date_filter(date):
        """Formatta date in template"""
        from utils.helpers import format_date_ita
        return format_date_ita(date)
    
    @app.template_filter('format_ore')
    def format_ore_filter(ore):
        """Formatta ore in template"""
        from utils.helpers import format_ore
        return format_ore(ore)
    
    @app.template_filter('badge_diff_ore')
    def badge_diff_ore_filter(differenza):
        """Badge differenza ore"""
        from utils.helpers import get_badge_differenza_ore
        return get_badge_differenza_ore(differenza)
    
    @app.template_filter('classe_priorita')
    def classe_priorita_filter(priorita):
        """Classe CSS priorità avviso"""
        from utils.helpers import get_classe_priorita
        return get_classe_priorita(priorita)
    
    # Route root
    @app.route('/')
    def index():
        """Redirect a dashboard o login"""
        from flask import session
        if 'user_id' in session:
            return redirect(url_for('dashboard.index'))
        return redirect(url_for('auth.login'))
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        from flask import render_template
        return render_template('404.html'), 404
    
    @app.errorhandler(500)
    def server_error(e):
        from flask import render_template
        return render_template('500.html'), 500
    
    ## Elimina Warning 404 
    @app.route('/favicon.ico')
    def favicon():
        """Serve favicon o ritorna 204 No Content"""
        return '', 204

    
    return app


def initialize_database():
    """Inizializza database se necessario"""
    
    if not DatabaseConnection.check_initialization():
        print("  DATABASE NON INIZIALIZZATO")
        print("Avvio inizializzazione automatica...\n")
        
        from init_db import initialize_database as init_db
        
        if init_db():
            DatabaseConnection.mark_initialized()
            print("\n✓ Database pronto per l'uso!\n")
            return True
        else:
            print("\n Errore inizializzazione database")
            print("Controlla configurazione MySQL in config.py\n")
            return False
    else:
        print(" Database già inizializzato")
        return True
    


if __name__ == '__main__':
    print("🍽️  GESTIONE TURNI RISTORANTE - Avvio Applicazione")
    
    # Check e inizializza database
    if not initialize_database():
        print("Impossibile avviare l'applicazione senza database")
        exit(1)
    
    # Crea app
    app = create_app('development')
    
    # Avvia server
    print(" Server in esecuzione su: http://localhost:5000")
    print("\n Credenziali di accesso:")
    print("   Admin:        admin@ristorante.com / admin123")
    print("   Responsabile: responsabile@ristorante.com / resp123")
    print("   Dipendente:   mario.rossi@gmail.com / mario123")
    print("Premi CTRL+C per fermare il server\n")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )