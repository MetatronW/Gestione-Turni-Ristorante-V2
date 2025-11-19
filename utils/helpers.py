"""
Helper functions comuni
Gestione Turni Ristorante
"""
from datetime import datetime, timedelta
import locale

# Imposta locale italiano (gestione errori)
try:
    locale.setlocale(locale.LC_TIME, 'it_IT.UTF-8')
except:
    try:
        locale.setlocale(locale.LC_TIME, 'Italian')
    except:
        pass  # Fallback a inglese se italiano non disponibile


def get_lunedi_settimana(data=None):
    """
    Ottiene il lunedì della settimana contenente una data
    
    Args:
        data: Data di riferimento (default: oggi)
        
    Returns:
        datetime.date del lunedì
    """
    if data is None:
        data = datetime.now().date()
    
    # 0 = Lunedì, 6 = Domenica
    giorni_da_lunedi = data.weekday()
    lunedi = data - timedelta(days=giorni_da_lunedi)
    
    return lunedi


def get_settimana_corrente():
    """
    Ottiene date inizio e fine settimana corrente (Lun-Dom)
    
    Returns:
        (datetime.date, datetime.date): (lunedi, domenica)
    """
    lunedi = get_lunedi_settimana()
    domenica = lunedi + timedelta(days=6)
    
    return lunedi, domenica


def get_giorni_settimana(lunedi):
    """
    Genera lista di 7 date consecutive partendo da lunedì
    
    Args:
        lunedi: Data lunedì (datetime.date)
        
    Returns:
        Lista di 7 datetime.date
    """
    return [lunedi + timedelta(days=i) for i in range(7)]


def format_date_ita(data, formato='%d/%m/%Y'):
    """
    Formatta data in italiano
    
    Args:
        data: datetime.date o datetime
        formato: Formato strftime
        
    Returns:
        Stringa data formattata
    """
    if isinstance(data, str):
        return data
    
    if data is None:
        return ""
    
    try:
        return data.strftime(formato)
    except:
        return str(data)


def format_nome_giorno(data, formato='%A'):
    """
    Ottiene nome giorno in italiano
    
    Args:
        data: datetime.date
        formato: '%A' (completo) o '%a' (abbreviato)
        
    Returns:
        Nome giorno
    """
    # Usa sempre dizionario hardcoded per evitare problemi locale
    giorni_completi = ['Lunedì', 'Martedì', 'Mercoledì', 'Giovedì', 'Venerdì', 'Sabato', 'Domenica']
    giorni_brevi = ['Lun', 'Mar', 'Mer', 'Gio', 'Ven', 'Sab', 'Dom']
    
    if formato == '%a':
        return giorni_brevi[data.weekday()]
    else:
        return giorni_completi[data.weekday()]


def format_ore(ore):
    """
    Formatta ore decimali in stringa leggibile
    
    Args:
        ore: Numero ore (float/int)
        
    Returns:
        Stringa formattata (es: "8.0h", "+2.5h", "-1.0h")
    """
    if ore is None:
        return "0h"
    
    ore_float = float(ore)
    
    if ore_float > 0:
        return f"+{ore_float:.1f}h"
    elif ore_float < 0:
        return f"{ore_float:.1f}h"
    else:
        return "0h"


def get_badge_differenza_ore(differenza):
    """
    Ritorna classe CSS badge in base alla differenza ore
    
    Args:
        differenza: Ore di differenza (float)
        
    Returns:
        Dict {
            'classe': str,  # Classe CSS Tailwind
            'icona': str,   # Emoji/icona
            'testo': str    # Descrizione
        }
    """
    if differenza > 5:
        return {
            'classe': 'bg-red-100 text-red-800',
            'icona': '🔥',
            'testo': 'Straordinario eccessivo'
        }
    elif differenza > 0:
        return {
            'classe': 'bg-green-100 text-green-800',
            'icona': '✅',
            'testo': 'Ore extra'
        }
    elif differenza < -2:
        return {
            'classe': 'bg-yellow-100 text-yellow-800',
            'icona': '⚠️',
            'testo': 'Sotto contratto'
        }
    else:
        return {
            'classe': 'bg-blue-100 text-blue-800',
            'icona': '👍',
            'testo': 'In regola'
        }


def get_classe_priorita(priorita):
    """
    Ritorna classe CSS per badge priorità avviso
    
    Args:
        priorita: 'bassa', 'normale', 'alta', 'urgente'
        
    Returns:
        Classe CSS Tailwind
    """
    classi = {
        'bassa': 'bg-gray-100 text-gray-800',
        'normale': 'bg-blue-100 text-blue-800',
        'alta': 'bg-yellow-100 text-yellow-800',
        'urgente': 'bg-red-100 text-red-800'
    }
    
    return classi.get(priorita, 'bg-gray-100 text-gray-800')


def calcola_periodo_settimane(data_inizio, data_fine):
    """
    Calcola numero settimane tra due date
    
    Args:
        data_inizio: Data inizio
        data_fine: Data fine
        
    Returns:
        Numero settimane (int)
    """
    delta = data_fine - data_inizio
    return delta.days // 7


def get_mese_anno_ita(data):
    """
    Formatta mese e anno in italiano
    
    Args:
        data: datetime.date
        
    Returns:
        Stringa "Mese Anno" (es: "Novembre 2025")
    """
    try:
        return data.strftime('%B %Y').capitalize()
    except:
        mesi = [
            'Gennaio', 'Febbraio', 'Marzo', 'Aprile', 'Maggio', 'Giugno',
            'Luglio', 'Agosto', 'Settembre', 'Ottobre', 'Novembre', 'Dicembre'
        ]
        return f"{mesi[data.month - 1]} {data.year}"


def is_weekend(data):
    """
    Verifica se una data è weekend (Sabato/Domenica)
    
    Args:
        data: datetime.date
        
    Returns:
        bool
    """
    return data.weekday() in [5, 6]  # 5=Sabato, 6=Domenica


def flash_success(message):
    """Helper per flash message successo"""
    from flask import flash
    flash(message, 'success')


def flash_error(message):
    """Helper per flash message errore"""
    from flask import flash
    flash(message, 'danger')


def flash_warning(message):
    """Helper per flash message warning"""
    from flask import flash
    flash(message, 'warning')


def flash_info(message):
    """Helper per flash message info"""
    from flask import flash
    flash(message, 'info')