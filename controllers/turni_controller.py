"""
Turni Controller  - Gestione turni (solo admin)
Gestione Turni Ristorante
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from utils.decorators import login_required, admin_required, primo_accesso_check
from utils.helpers import get_lunedi_settimana, get_giorni_settimana
from utils.validators import validate_date, validate_fascia_oraria
from models.turno import Turno
from models.dipendente import Dipendente
from models.ore_extra import OreExtra
from datetime import datetime, timedelta

turni_bp = Blueprint('turni', __name__)


def parse_turni_from_form(form_data, lunedi):
    """
    Parse turni dal form (helper centralizzato)
    Returns: lista turni [(data, fascia, id_dip, note), ...]
    """
    turni_data = []
    
    for key, value in form_data.items():
        if not key.startswith('turno[') or not value:
            continue
        
        try:
            # Parse: turno[1][0][12-15] -> id_dip=1, giorno=0, fascia=12-15
            parts = key.replace('turno[', '').replace(']', '').split('[')
            id_dipendente = int(parts[0])
            giorno_offset = int(parts[1])
            fascia_oraria = parts[2]
            
            if not validate_fascia_oraria(fascia_oraria):
                continue
            
            data_turno = lunedi + timedelta(days=giorno_offset)
            note = form_data.get(f'note[{id_dipendente}][{giorno_offset}]', None)
            
            turni_data.append((data_turno, fascia_oraria, id_dipendente, note))
            
        except (ValueError, IndexError):
            continue
    
    return turni_data


@turni_bp.route('/inserisci-turni', methods=['GET', 'POST'])
@admin_required
@primo_accesso_check
def inserisci_turni():
    """Form inserimento turni settimanale (batch)"""
    
    if request.method == 'POST':
        lunedi_str = request.form.get('lunedi')
        lunedi = validate_date(lunedi_str)
        
        if not lunedi:
            flash('Data settimana non valida', 'danger')
            return redirect(url_for('turni.inserisci_turni'))
        
        # Parse turni con helper
        turni_data = parse_turni_from_form(request.form, lunedi)
        
        if not turni_data:
            flash('Nessun turno da inserire', 'warning')
            return redirect(url_for('turni.inserisci_turni'))
        
        # Inserimento batch
        successi, errori = Turno.create_batch(turni_data)
        
        if successi > 0:
            flash(f'{successi} turni inseriti', 'success')
        
        if errori:
            for err in errori[:3]:  # Max 3 errori mostrati
                flash(f"Errore: {err['errore']}", 'danger')
        
        return redirect(url_for('dashboard.dashboard', data=lunedi_str))
    
    # GET: Mostra form
    data_param = request.args.get('data')
    lunedi = get_lunedi_settimana(validate_date(data_param)) if data_param else get_lunedi_settimana()
    
    return render_template(
        'inserisci_turni.html',
        dipendenti=Dipendente.get_all(attivi_only=True),
        giorni=get_giorni_settimana(lunedi),
        fasce=Turno.get_fasce_disponibili(),
        lunedi=lunedi
    )


@turni_bp.route('/modifica-turno/<int:id_turno>', methods=['POST'])
@admin_required
@primo_accesso_check
def modifica_turno(id_turno):
    """Modifica turno (AJAX)"""
    fascia_oraria = request.form.get('fascia_oraria')
    note = request.form.get('note', '')
    
    if fascia_oraria and not validate_fascia_oraria(fascia_oraria):
        return jsonify({'success': False, 'error': 'Fascia non valida'}), 400
    
    try:
        if Turno.update(id_turno, fascia_oraria=fascia_oraria, note=note or None):
            return jsonify({'success': True, 'message': 'Turno aggiornato'})
        else:
            return jsonify({'success': False, 'error': 'Errore aggiornamento'}), 500
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@turni_bp.route('/elimina-turno/<int:id_turno>', methods=['POST'])
@admin_required
@primo_accesso_check
def elimina_turno(id_turno):
    """Elimina turno (AJAX)"""
    if Turno.delete(id_turno):
        return jsonify({'success': True, 'message': 'Turno eliminato'})
    else:
        return jsonify({'success': False, 'error': 'Errore eliminazione'}), 500


@turni_bp.route('/aggiungi-ore-extra/<int:id_dipendente>', methods=['POST'])
@admin_required
@primo_accesso_check
def aggiungi_ore_extra(id_dipendente):
    """Aggiungi ore extra (straordinari/assenze/recuperi)"""
    data_rif = validate_date(request.form.get('data_riferimento'))
    tipo = request.form.get('tipo')
    motivo = request.form.get('motivo', '').strip()
    
    # Validazioni quick
    if not data_rif or tipo not in OreExtra.get_tipi_disponibili() or not motivo:
        flash('Dati non validi', 'danger')
        return redirect(request.referrer or url_for('dashboard.ore_lavorate'))
    
    try:
        ore = float(request.form.get('ore'))
        if OreExtra.create(id_dipendente, data_rif, tipo, ore, motivo):
            flash('Ore extra registrate', 'success')
        else:
            flash('Errore registrazione', 'danger')
    except (ValueError, TypeError) as e:
        flash(str(e), 'danger')
    
    return redirect(request.referrer or url_for('dashboard.ore_lavorate'))


@turni_bp.route('/elimina-ore-extra/<int:id_ore_extra>', methods=['POST'])
@admin_required
@primo_accesso_check
def elimina_ore_extra(id_ore_extra):
    """Elimina ore extra"""
    flash('Ore extra eliminate' if OreExtra.delete(id_ore_extra) else 'Errore eliminazione', 
          'success' if OreExtra.delete(id_ore_extra) else 'danger')
    return redirect(request.referrer or url_for('dashboard.ore_lavorate'))