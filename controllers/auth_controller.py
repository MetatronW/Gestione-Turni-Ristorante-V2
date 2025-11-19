"""
Auth Controller - Gestione autenticazione
Gestione Turni Ristorante
"""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.user import User
from utils.validators import validate_email, validate_password

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Login utente"""
    
    # Se già loggato, redirect dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Validazione input
        if not email or not password:
            flash('Email e password obbligatorie', 'danger')
            return render_template('login.html')
        
        if not validate_email(email):
            flash('Email non valida', 'danger')
            return render_template('login.html')
        
        # Autentica
        user = User.authenticate(email, password)
        
        if not user:
            flash('Credenziali non valide', 'danger')
            return render_template('login.html')
        
        # Verifica se dipendente attivo
        if user['ruolo_sistema'] == 'dipendente' and not user.get('attivo', True):
            flash('Account disattivato. Contatta amministratore.', 'danger')
            return render_template('login.html')
        
        # Salva in sessione
        session['user_id'] = user['id_user']
        session['nome'] = user['nome']
        session['cognome'] = user['cognome']
        session['email'] = user['email']
        session['ruolo_sistema'] = user['ruolo_sistema']
        session['primo_accesso'] = user['primo_accesso']
        
        if user.get('id_dipendente'):
            session['id_dipendente'] = user['id_dipendente']
            session['ruolo_lavoro'] = user.get('ruolo_lavoro', '')
        
        # Redirect in base a primo_accesso
        if user['primo_accesso']:
            flash('Primo accesso: cambia la tua password', 'info')
            return redirect(url_for('auth.primo_accesso'))
        
        flash(f"Benvenuto {user['nome']}!", 'success')
        return redirect(url_for('dashboard.index'))
    
    return render_template('login.html')


@auth_bp.route('/primo-accesso', methods=['GET', 'POST'])
def primo_accesso():
    """Cambio password obbligatorio al primo accesso"""
    
    # Verifica login
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    # Se non è primo accesso, redirect dashboard
    if not session.get('primo_accesso', False):
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        nuova_password = request.form.get('nuova_password', '')
        conferma_password = request.form.get('conferma_password', '')
        
        # Validazioni
        is_valid, error_msg = validate_password(nuova_password)
        if not is_valid:
            flash(error_msg, 'danger')
            return render_template('primo_accesso.html')
        
        if nuova_password != conferma_password:
            flash('Le password non coincidono', 'danger')
            return render_template('primo_accesso.html')
        
        # Aggiorna password
        if User.update_password(session['user_id'], nuova_password):
            session['primo_accesso'] = False
            flash('Password aggiornata con successo!', 'success')
            return redirect(url_for('dashboard.index'))
        else:
            flash('Errore aggiornamento password', 'danger')
    
    return render_template('primo_accesso.html')


@auth_bp.route('/logout')
def logout():
    """Logout utente"""
    nome = session.get('nome', 'Utente')
    session.clear()
    flash(f'Arrivederci {nome}!', 'info')
    return redirect(url_for('auth.login'))