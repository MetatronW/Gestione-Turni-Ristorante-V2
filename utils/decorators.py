"""
Decoratori per autenticazione e autorizzazione
Gestione Turni Ristorante
"""
from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    """
    Decorator per route che richiedono autenticazione
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Devi effettuare il login per accedere a questa pagina', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """
    Decorator per route riservate agli admin
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Devi effettuare il login per accedere a questa pagina', 'warning')
            return redirect(url_for('auth.login'))
        
        if session.get('ruolo_sistema') != 'admin':
            flash('Accesso negato: solo per amministratori', 'danger')
            return redirect(url_for('dashboard.index'))
        
        return f(*args, **kwargs)
    return decorated_function


def primo_accesso_check(f):
    """
    Decorator per verificare se utente deve cambiare password
    Redirige a /primo-accesso se necessario
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' in session and session.get('primo_accesso', False):
            # Permetti solo accesso a /primo-accesso e /logout
            from flask import request
            if request.endpoint not in ['auth.primo_accesso', 'auth.logout']:
                return redirect(url_for('auth.primo_accesso'))
        return f(*args, **kwargs)
    return decorated_function