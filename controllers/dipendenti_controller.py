"""
Dipendenti Controller  - Gestione dipendenti (solo admin)
Gestione Turni Ristorante
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash
from utils.decorators import login_required, admin_required, primo_accesso_check
from utils.validators import validate_email, validate_password, validate_telefono, validate_date
from models.user import User
from models.dipendente import Dipendente

dipendenti_bp = Blueprint('dipendenti', __name__)


def validate_dipendente_form(form_data, is_edit=False):
    """
    Valida form dipendente (centralizzato)
    Returns: (is_valid, errors_list)
    """
    errors = []
    
    # Campi base
    if not form_data.get('nome', '').strip():
        errors.append('Nome obbligatorio')
    if not form_data.get('cognome', '').strip():
        errors.append('Cognome obbligatorio')
    
    email = form_data.get('email', '').strip()
    if not email:
        errors.append('Email obbligatoria')
    elif not validate_email(email):
        errors.append('Email non valida')
    
    # Password (solo creazione)
    if not is_edit:
        password = form_data.get('password', '')
        if not password:
            errors.append('Password obbligatoria')
        else:
            is_valid, msg = validate_password(password)
            if not is_valid:
                errors.append(msg)
    
    # Ruolo sistema
    ruolo_sistema = form_data.get('ruolo_sistema')
    if not is_edit and ruolo_sistema not in ['admin', 'dipendente']:
        errors.append('Ruolo sistema non valido')
    
    # Se dipendente, valida campi extra
    if ruolo_sistema == 'dipendente' or is_edit:
        ruolo_lavoro = form_data.get('ruolo_lavoro')
        if ruolo_lavoro and ruolo_lavoro not in Dipendente.get_ruoli_lavoro():
            errors.append('Ruolo lavoro non valido')
        
        telefono = form_data.get('telefono', '').strip()
        if telefono and not validate_telefono(telefono):
            errors.append('Telefono non valido')
        
        ore_str = form_data.get('ore_contratto')
        if ore_str:
            try:
                ore = int(ore_str)
                if ore < 1 or ore > 48:
                    errors.append('Ore contratto deve essere 1-48')
            except ValueError:
                errors.append('Ore contratto non valide')
    
    return len(errors) == 0, errors


@dipendenti_bp.route('/dipendenti')
@admin_required
@primo_accesso_check
def lista_dipendenti():
    """Lista tutti gli utenti (admin e dipendenti)"""
    
    # Ottieni tutti gli utenti con dati completi dipendente
    utenti = User.get_all()
    
    # Separa admin e dipendenti
    admins = [u for u in utenti if u['ruolo_sistema'] == 'admin']
    dipendenti_raw = [u for u in utenti if u['ruolo_sistema'] == 'dipendente']
    
    # Arricchisci dipendenti con dati completi se mancanti
    dipendenti = []
    for dip in dipendenti_raw:
        # Se mancano dati, recuperali esplicitamente
        if not dip.get('telefono') or not dip.get('ore_settimanali_contratto'):
            from models.dipendente import Dipendente
            dip_completo = Dipendente.get_by_id(dip['id_dipendente'])
            if dip_completo:
                dip.update(dip_completo)
        dipendenti.append(dip)
    
    # Ruoli lavoro disponibili
    ruoli_lavoro = Dipendente.get_ruoli_lavoro()
    
    return render_template(
        'gestione_dipendenti.html',
        admins=admins,
        dipendenti=dipendenti,
        ruoli_lavoro=ruoli_lavoro
    )


@dipendenti_bp.route('/aggiungi-dipendente', methods=['POST'])
@admin_required
@primo_accesso_check
def aggiungi_dipendente():
    """Crea nuovo dipendente o admin"""
    
    # Validazioni centralizzate
    is_valid, errors = validate_dipendente_form(request.form)
    if not is_valid:
        for error in errors:
            flash(error, 'danger')
        return redirect(url_for('dipendenti.lista_dipendenti'))
    
    # Dati sanitizzati
    nome = request.form.get('nome', '').strip()
    cognome = request.form.get('cognome', '').strip()
    email = request.form.get('email', '').strip()
    password = request.form.get('password', '')
    ruolo_sistema = request.form.get('ruolo_sistema')
    
    # Crea user
    id_user = User.create(nome, cognome, email, password, ruolo_sistema)
    if not id_user:
        flash('Errore creazione utente (email già esistente?)', 'danger')
        return redirect(url_for('dipendenti.lista_dipendenti'))
    
    # Se dipendente, crea record dipendente
    if ruolo_sistema == 'dipendente':
        ruolo_lavoro = request.form.get('ruolo_lavoro')
        telefono = request.form.get('telefono', '').strip() or None
        ore_contratto = int(request.form.get('ore_contratto', 40))
        data_assunzione = validate_date(request.form.get('data_assunzione'))
        
        id_dipendente = Dipendente.create(id_user, ruolo_lavoro, telefono, ore_contratto, data_assunzione)
        
        if not id_dipendente:
            User.delete(id_user)  # Rollback
            flash('Errore creazione dipendente', 'danger')
            return redirect(url_for('dipendenti.lista_dipendenti'))
    
    flash(f"{'Admin' if ruolo_sistema == 'admin' else 'Dipendente'} {nome} {cognome} creato", 'success')
    return redirect(url_for('dipendenti.lista_dipendenti'))


@dipendenti_bp.route('/modifica-dipendente/<int:id_user>', methods=['POST'])
@admin_required
@primo_accesso_check
def modifica_dipendente(id_user):
    """Modifica utente esistente"""
    
    # Validazioni
    is_valid, errors = validate_dipendente_form(request.form, is_edit=True)
    if not is_valid:
        for error in errors:
            flash(error, 'danger')
        return redirect(url_for('dipendenti.lista_dipendenti'))
    
    # Aggiorna user
    nome = request.form.get('nome', '').strip()
    cognome = request.form.get('cognome', '').strip()
    email = request.form.get('email', '').strip()
    
    if not User.update(id_user, nome=nome, cognome=cognome, email=email):
        flash('Errore aggiornamento utente', 'danger')
        return redirect(url_for('dipendenti.lista_dipendenti'))
    
    # Se dipendente, aggiorna dati
    dipendente = Dipendente.get_by_user_id(id_user)
    if dipendente:
        ruolo_lavoro = request.form.get('ruolo_lavoro')
        telefono = request.form.get('telefono', '').strip() or None
        ore_contratto = int(request.form.get('ore_contratto', 40))
        attivo = request.form.get('attivo', 'on') == 'on'
        
        if not Dipendente.update(dipendente['id_dipendente'], ruolo_lavoro=ruolo_lavoro, 
                                 telefono=telefono, ore_settimanali_contratto=ore_contratto, attivo=attivo):
            flash('Errore aggiornamento dipendente', 'danger')
            return redirect(url_for('dipendenti.lista_dipendenti'))
    
    flash(f'Utente {nome} {cognome} aggiornato', 'success')
    return redirect(url_for('dipendenti.lista_dipendenti'))


@dipendenti_bp.route('/elimina-dipendente/<int:id_user>', methods=['POST'])
@admin_required
@primo_accesso_check
def elimina_dipendente(id_user):
    """Elimina utente"""
    from flask import session
    
    # Previeni auto-eliminazione
    if id_user == session.get('user_id'):
        flash('Non puoi eliminare il tuo account', 'danger')
        return redirect(url_for('dipendenti.lista_dipendenti'))
    
    user = User.get_by_id(id_user)
    if not user:
        flash('Utente non trovato', 'danger')
        return redirect(url_for('dipendenti.lista_dipendenti'))
    
    nome_completo = f"{user['nome']} {user['cognome']}"
    
    if User.delete(id_user):
        flash(f'Utente {nome_completo} eliminato', 'success')
    else:
        flash(f'Errore eliminazione (turni associati?)', 'danger')
    
    return redirect(url_for('dipendenti.lista_dipendenti'))


@dipendenti_bp.route('/reset-password/<int:id_user>', methods=['POST'])
@admin_required
@primo_accesso_check
def reset_password(id_user):
    """Reset password utente"""
    nuova_password = request.form.get('nuova_password', '')
    
    is_valid, error_msg = validate_password(nuova_password)
    if not is_valid:
        flash(error_msg, 'danger')
        return redirect(url_for('dipendenti.lista_dipendenti'))
    
    user = User.get_by_id(id_user)
    if not user:
        flash('Utente non trovato', 'danger')
        return redirect(url_for('dipendenti.lista_dipendenti'))
    
    if User.update_password(id_user, nuova_password):
        flash(f"Password resettata per {user['nome']} {user['cognome']}", 'success')
    else:
        flash('Errore reset password', 'danger')
    
    return redirect(url_for('dipendenti.lista_dipendenti'))