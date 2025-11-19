"""
Disponibilità Controller  - Gestione ferie/permessi
Gestione Turni Ristorante
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from utils.decorators import login_required, primo_accesso_check
from utils.validators import validate_date
from models.disponibilita import Disponibilita
from datetime import datetime

disponibilita_bp = Blueprint('disponibilita', __name__)


def get_user_context():
    """Helper per dati utente (ruolo e id_dipendente)"""
    return {
        'is_admin': session.get('ruolo_sistema') == 'admin',
        'id_dipendente': session.get('id_dipendente')
    }


@disponibilita_bp.route('/disponibilita')
@login_required
@primo_accesso_check
def gestione_disponibilita():
    """Gestione ferie/permessi (admin: tutte, dipendente: proprie)"""
    ctx = get_user_context()
    
    if ctx['is_admin']:
        # Admin vede tutte + alert ferie scadenza
        disponibilita_pending = Disponibilita.get_pending()
        disponibilita_approvate = Disponibilita.get_all(approvate_only=True)
        alert_ferie = Disponibilita.check_ferie_scadenza(10) if datetime.now().month == 12 else []
        
        return render_template(
            'disponibilita.html',
            disponibilita_pending=disponibilita_pending,
            disponibilita_approvate=disponibilita_approvate,
            alert_ferie=alert_ferie,
            is_admin=True,
            tipi_disponibilita=Disponibilita.get_tipi_disponibilita()
        )
    else:
        # Dipendente vede solo sue
        if not ctx['id_dipendente']:
            flash('Account non associato a dipendente', 'danger')
            return redirect(url_for('dashboard.index'))
        
        return render_template(
            'disponibilita.html',
            mie_richieste=Disponibilita.get_all(id_dipendente=ctx['id_dipendente']),
            is_admin=False,
            tipi_disponibilita=Disponibilita.get_tipi_disponibilita()
        )


@disponibilita_bp.route('/richiedi-assenza', methods=['POST'])
@login_required
@primo_accesso_check
def richiedi_assenza():
    """Crea richiesta ferie/permesso/malattia"""
    ctx = get_user_context()
    
    # Determina id_dipendente (admin può scegliere, dipendente usa proprio)
    if ctx['is_admin']:
        id_dipendente = int(request.form.get('id_dipendente', 0))
        if not id_dipendente:
            flash('Dipendente non selezionato', 'danger')
            return redirect(url_for('disponibilita.gestione_disponibilita'))
    else:
        id_dipendente = ctx['id_dipendente']
        if not id_dipendente:
            flash('Account non valido', 'danger')
            return redirect(url_for('dashboard.index'))
    
    # Validazioni
    data_inizio = validate_date(request.form.get('data_inizio'))
    data_fine = validate_date(request.form.get('data_fine'))
    tipo = request.form.get('tipo')
    motivo = request.form.get('motivo', '').strip()
    
    if not data_inizio or not data_fine:
        flash('Date non valide', 'danger')
        return redirect(url_for('disponibilita.gestione_disponibilita'))
    
    if data_inizio > data_fine:
        flash('Data inizio > data fine', 'danger')
        return redirect(url_for('disponibilita.gestione_disponibilita'))
    
    if tipo not in Disponibilita.get_tipi_disponibilita():
        flash('Tipo non valido', 'danger')
        return redirect(url_for('disponibilita.gestione_disponibilita'))
    
    # Crea richiesta
    try:
        if Disponibilita.create(id_dipendente, data_inizio, data_fine, tipo, motivo or None):
            giorni = (data_fine - data_inizio).days + 1
            flash(f'Richiesta {tipo} creata ({giorni} giorni)', 'success')
        else:
            flash('Errore creazione richiesta', 'danger')
    except ValueError as e:
        flash(str(e), 'danger')
    
    return redirect(url_for('disponibilita.gestione_disponibilita'))


@disponibilita_bp.route('/approva-assenza/<int:id_disponibilita>', methods=['POST'])
@login_required
@primo_accesso_check
def approva_assenza(id_disponibilita):
    """Approva/Rifiuta richiesta (solo admin)"""
    if not get_user_context()['is_admin']:
        flash('Accesso negato', 'danger')
        return redirect(url_for('disponibilita.gestione_disponibilita'))
    
    azione = request.form.get('azione')
    if azione not in ['approva', 'rifiuta']:
        flash('Azione non valida', 'danger')
        return redirect(url_for('disponibilita.gestione_disponibilita'))
    
    disp = Disponibilita.get_by_id(id_disponibilita)
    if not disp:
        flash('Richiesta non trovata', 'danger')
        return redirect(url_for('disponibilita.gestione_disponibilita'))
    
    nome = f"{disp['nome']} {disp['cognome']}"
    
    if Disponibilita.approva(id_disponibilita, approva=(azione == 'approva')):
        msg = f"Richiesta {disp['tipo']} di {nome} {'approvata' if azione == 'approva' else 'rifiutata'}"
        flash(msg, 'success' if azione == 'approva' else 'info')
    else:
        flash('Errore operazione', 'danger')
    
    return redirect(url_for('disponibilita.gestione_disponibilita'))


@disponibilita_bp.route('/elimina-disponibilita/<int:id_disponibilita>', methods=['POST'])
@login_required
@primo_accesso_check
def elimina_disponibilita(id_disponibilita):
    """Elimina richiesta (admin: tutte, dipendente: solo proprie non approvate)"""
    ctx = get_user_context()
    disp = Disponibilita.get_by_id(id_disponibilita)
    
    if not disp:
        flash('Richiesta non trovata', 'danger')
        return redirect(url_for('disponibilita.gestione_disponibilita'))
    
    # Check permessi
    if not ctx['is_admin']:
        if disp['id_dipendente'] != ctx['id_dipendente']:
            flash('Non puoi eliminare richieste altrui', 'danger')
            return redirect(url_for('disponibilita.gestione_disponibilita'))
        if disp['approvato']:
            flash('Non puoi eliminare richieste approvate', 'danger')
            return redirect(url_for('disponibilita.gestione_disponibilita'))
    
    # Elimina
    flash('Richiesta eliminata' if Disponibilita.delete(id_disponibilita) else 'Errore eliminazione',
          'success' if Disponibilita.delete(id_disponibilita) else 'danger')
    
    return redirect(url_for('disponibilita.gestione_disponibilita'))