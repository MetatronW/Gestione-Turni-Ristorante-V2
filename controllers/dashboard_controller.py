"""
Dashboard Controller - Visualizzazione turni e report ore
Gestione Turni Ristorante
"""
from flask import Blueprint, render_template, request, redirect, url_for, session
from utils.decorators import login_required, primo_accesso_check
from utils.helpers import get_lunedi_settimana, get_settimana_corrente, get_giorni_settimana
from models.turno import Turno
from models.dipendente import Dipendente
from models.disponibilita import Disponibilita
from datetime import datetime, timedelta

dashboard_bp = Blueprint('dashboard', __name__)


def prepare_turni_grid(lunedi, domenica, dipendenti):
    """
    Helper: prepara dati griglia turni (centralizzato)
    Returns: (turni_grid, ferie_grid, ore_giornaliere)
    """
    # Ottieni turni settimana
    turni = Turno.get_by_settimana(lunedi, domenica)
    
    # Inizializza strutture
    turni_grid = {}
    ferie_grid = {}
    ore_giornaliere = {}
    
    for dip in dipendenti:
        id_dip = dip['id_dipendente']
        turni_grid[id_dip] = {}
        ferie_grid[id_dip] = {}
        ore_giornaliere[id_dip] = {}
        
        for i in range(7):
            data = str(lunedi + timedelta(days=i))
            turni_grid[id_dip][data] = []
            ferie_grid[id_dip][data] = Disponibilita.check_in_ferie(id_dip, lunedi + timedelta(days=i))
            ore_giornaliere[id_dip][data] = 0
    
    # Popola grid
    for turno in turni:
        id_dip = turno['id_dipendente']
        data = str(turno['data_turno'])
        if id_dip in turni_grid and data in turni_grid[id_dip]:
            turni_grid[id_dip][data].append(turno)
            ore_giornaliere[id_dip][data] += Turno.get_ore_fascia(turno['fascia_oraria'])
    
    return turni_grid, ferie_grid, ore_giornaliere


@dashboard_bp.route('/')
@login_required
@primo_accesso_check
def index():
    """Redirect a dashboard"""
    return dashboard()


@dashboard_bp.route('/dashboard')
@login_required
@primo_accesso_check
def dashboard():
    """Dashboard principale - Griglia turni settimanale"""
    
    # Ottieni settimana (da query param o corrente)
    data_param = request.args.get('data')
    if data_param:
        try:
            data_ref = datetime.strptime(data_param, '%Y-%m-%d').date()
            lunedi = get_lunedi_settimana(data_ref)
        except ValueError:
            lunedi, _ = get_settimana_corrente()
    else:
        lunedi, _ = get_settimana_corrente()
    
    domenica = lunedi + timedelta(days=6)
    
    # Dipendenti attivi
    dipendenti = Dipendente.get_all(attivi_only=True)
    
    # Prepara dati grid (helper centralizzato)
    turni_grid, ferie_grid, ore_giornaliere = prepare_turni_grid(lunedi, domenica, dipendenti)
    
    # Date navigazione
    lunedi_prec = lunedi - timedelta(days=7)
    lunedi_succ = lunedi + timedelta(days=7)
    
    return render_template(
        'dashboard.html',
        dipendenti=dipendenti,
        turni_grid=turni_grid,
        ferie_grid=ferie_grid,
        ore_giornaliere=ore_giornaliere,
        giorni=get_giorni_settimana(lunedi),
        lunedi=lunedi,
        domenica=domenica,
        lunedi_prec=lunedi_prec,
        lunedi_succ=lunedi_succ,
        is_admin=session.get('ruolo_sistema') == 'admin'
    )


@dashboard_bp.route('/ore-lavorate')
@login_required
@primo_accesso_check
def ore_lavorate():
    """Report ore lavorate (admin: tutti, dipendente: solo proprio)"""
    
    is_admin = session.get('ruolo_sistema') == 'admin'
    
    # Ottieni settimana
    data_param = request.args.get('data')
    if data_param:
        try:
            data_ref = datetime.strptime(data_param, '%Y-%m-%d').date()
            lunedi = get_lunedi_settimana(data_ref)
        except ValueError:
            lunedi, _ = get_settimana_corrente()
    else:
        lunedi, _ = get_settimana_corrente()
    
    domenica = lunedi + timedelta(days=6)
    
    # Ottieni dipendenti (admin: tutti, dipendente: solo se stesso)
    if is_admin:
        dipendenti = Dipendente.get_all(attivi_only=True)
    else:
        id_dipendente = session.get('id_dipendente')
        if not id_dipendente:
            return "Errore: account non associato a dipendente", 403
        dipendente = Dipendente.get_by_id(id_dipendente)
        dipendenti = [dipendente] if dipendente else []
    
    # Calcola ore per ogni dipendente
    report_ore = []
    for dip in dipendenti:
        calcolo = Turno.calcola_ore_dipendente(dip['id_dipendente'], lunedi, domenica)
        if calcolo:
            report_ore.append({
                'dipendente': dip,
                **calcolo  # Unpacking: ore_turni, ore_straordinari, etc.
            })
    
    # Date navigazione
    lunedi_prec = lunedi - timedelta(days=7)
    lunedi_succ = lunedi + timedelta(days=7)
    
    return render_template(
        'ore_lavorate.html',
        report_ore=report_ore,
        lunedi=lunedi,
        domenica=domenica,
        lunedi_prec=lunedi_prec,
        lunedi_succ=lunedi_succ,
        is_admin=is_admin
    )