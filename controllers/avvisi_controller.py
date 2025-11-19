"""
Avvisi Controller - Gestione bacheca avvisi
Gestione Turni Ristorante
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from utils.decorators import login_required, primo_accesso_check
from models.avviso import Avviso

avvisi_bp = Blueprint('avvisi', __name__)


@avvisi_bp.route('/avvisi')
@login_required
@primo_accesso_check
def bacheca_avvisi():
    """
    Bacheca avvisi - Tutti possono visualizzare
    """
    
    # Ottieni tutti gli avvisi (ordinati per data, più recenti primi)
    avvisi = Avviso.get_all(limit=50)  # Max 50 avvisi
    
    # Conta per priorità
    counts = Avviso.count_by_priorita()
    
    is_admin = session.get('ruolo_sistema') == 'admin'
    
    return render_template(
        'avvisi.html',
        avvisi=avvisi,
        counts=counts,
        is_admin=is_admin
    )


@avvisi_bp.route('/inserisci-avviso', methods=['GET', 'POST'])
@login_required
@primo_accesso_check
def inserisci_avviso():
    """
    Form inserimento nuovo avviso (solo admin)
    """
    
    # Solo admin
    if session.get('ruolo_sistema') != 'admin':
        flash('Accesso negato: solo amministratori', 'danger')
        return redirect(url_for('avvisi.bacheca_avvisi'))
    
    if request.method == 'POST':
        titolo = request.form.get('titolo', '').strip()
        messaggio = request.form.get('messaggio', '').strip()
        priorita = request.form.get('priorita', 'normale')
        
        # Validazioni
        if not titolo or not messaggio:
            flash('Titolo e messaggio obbligatori', 'danger')
            return render_template(
                'inserisci_avviso.html',
                priorita_disponibili=Avviso.get_priorita_disponibili()
            )
        
        if len(titolo) > 200:
            flash('Titolo troppo lungo (max 200 caratteri)', 'danger')
            return render_template(
                'inserisci_avviso.html',
                priorita_disponibili=Avviso.get_priorita_disponibili()
            )
        
        if priorita not in Avviso.get_priorita_disponibili():
            flash('Priorità non valida', 'danger')
            return render_template(
                'inserisci_avviso.html',
                priorita_disponibili=Avviso.get_priorita_disponibili()
            )
        
        # Crea avviso
        try:
            id_avviso = Avviso.create(titolo, messaggio, priorita)
            
            if id_avviso:
                flash('Avviso pubblicato', 'success')
                return redirect(url_for('avvisi.bacheca_avvisi'))
            else:
                flash('Errore creazione avviso', 'danger')
                
        except ValueError as e:
            flash(str(e), 'danger')
    
    # GET: Mostra form
    return render_template(
        'inserisci_avviso.html',
        priorita_disponibili=Avviso.get_priorita_disponibili()
    )


@avvisi_bp.route('/modifica-avviso/<int:id_avviso>', methods=['POST'])
@login_required
@primo_accesso_check
def modifica_avviso(id_avviso):
    """
    Modifica avviso esistente (solo admin)
    """
    
    # Solo admin
    if session.get('ruolo_sistema') != 'admin':
        flash('Accesso negato', 'danger')
        return redirect(url_for('avvisi.bacheca_avvisi'))
    
    titolo = request.form.get('titolo', '').strip()
    messaggio = request.form.get('messaggio', '').strip()
    priorita = request.form.get('priorita')
    
    # Validazioni
    if not titolo or not messaggio:
        flash('Titolo e messaggio obbligatori', 'danger')
        return redirect(url_for('avvisi.bacheca_avvisi'))
    
    if len(titolo) > 200:
        flash('Titolo troppo lungo (max 200 caratteri)', 'danger')
        return redirect(url_for('avvisi.bacheca_avvisi'))
    
    if priorita and priorita not in Avviso.get_priorita_disponibili():
        flash('Priorità non valida', 'danger')
        return redirect(url_for('avvisi.bacheca_avvisi'))
    
    try:
        if Avviso.update(id_avviso, titolo=titolo, messaggio=messaggio, priorita=priorita):
            flash('Avviso aggiornato', 'success')
        else:
            flash('Errore aggiornamento avviso', 'danger')
            
    except ValueError as e:
        flash(str(e), 'danger')
    
    return redirect(url_for('avvisi.bacheca_avvisi'))


@avvisi_bp.route('/elimina-avviso/<int:id_avviso>', methods=['POST'])
@login_required
@primo_accesso_check
def elimina_avviso(id_avviso):
    """
    Elimina avviso (solo admin)
    """
    
    # Solo admin
    if session.get('ruolo_sistema') != 'admin':
        flash('Accesso negato', 'danger')
        return redirect(url_for('avvisi.bacheca_avvisi'))
    
    avviso = Avviso.get_by_id(id_avviso)
    
    if not avviso:
        flash('Avviso non trovato', 'danger')
        return redirect(url_for('avvisi.bacheca_avvisi'))
    
    if Avviso.delete(id_avviso):
        flash(f"Avviso '{avviso['titolo']}' eliminato", 'success')
    else:
        flash('Errore eliminazione avviso', 'danger')
    
    return redirect(url_for('avvisi.bacheca_avvisi'))