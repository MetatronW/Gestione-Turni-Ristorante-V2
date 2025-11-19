"""
Profilo Controller - Gestione profilo utente
Gestione Turni Ristorante
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from utils.decorators import login_required, primo_accesso_check
from utils.validators import validate_password
from models.user import User

profilo_bp = Blueprint('profilo', __name__)


@profilo_bp.route('/profilo', methods=['GET', 'POST'])
@login_required
@primo_accesso_check
def profilo():
    """
    Visualizza e modifica profilo utente
    Tutti gli utenti possono cambiare la propria password
    """
    
    user_id = session.get('user_id')
    user = User.get_by_id(user_id)
    
    if not user:
        flash('Errore caricamento profilo', 'danger')
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        azione = request.form.get('azione')
        
        if azione == 'cambia_password':
            password_attuale = request.form.get('password_attuale', '')
            nuova_password = request.form.get('nuova_password', '')
            conferma_password = request.form.get('conferma_password', '')
            
            # Verifica password attuale
            if not User.authenticate(user['email'], password_attuale):
                flash('Password attuale non corretta', 'danger')
                return render_template('profilo.html', user=user)
            
            # Validazioni nuova password
            is_valid, error_msg = validate_password(nuova_password)
            if not is_valid:
                flash(error_msg, 'danger')
                return render_template('profilo.html', user=user)
            
            if nuova_password != conferma_password:
                flash('Le nuove password non coincidono', 'danger')
                return render_template('profilo.html', user=user)
            
            # Aggiorna password
            if User.update_password(user_id, nuova_password):
                flash('Password aggiornata con successo', 'success')
                return redirect(url_for('profilo.profilo'))
            else:
                flash('Errore aggiornamento password', 'danger')
    
    return render_template('profilo.html', user=user)