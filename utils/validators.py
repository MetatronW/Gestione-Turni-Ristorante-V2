"""
Validatori per input utente
Gestione Turni Ristorante
"""
import re
from datetime import datetime

def validate_email(email):
    """
    Valida formato email
    
    Args:
        email: Stringa email
        
    Returns:
        True se valida, False altrimenti
    """
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password(password, min_length=6):
    """
    Valida password
    
    Args:
        password: Password da validare
        min_length: Lunghezza minima (default 6)
        
    Returns:
        (bool, str): (is_valid, error_message)
    """
    if not password:
        return False, "Password obbligatoria"
    
    if len(password) < min_length:
        return False, f"Password deve essere almeno {min_length} caratteri"
    
    # Opzionale: requisiti complessità
    # if not any(c.isupper() for c in password):
    #     return False, "Password deve contenere almeno una maiuscola"
    # if not any(c.isdigit() for c in password):
    #     return False, "Password deve contenere almeno un numero"
    
    return True, ""


def validate_date(date_str, format='%Y-%m-%d'):
    """
    Valida e converte stringa data
    
    Args:
        date_str: Stringa data
        format: Formato atteso (default ISO)
        
    Returns:
        datetime.date se valida, None altrimenti
    """
    if not date_str:
        return None
    
    try:
        dt = datetime.strptime(date_str, format)
        return dt.date()
    except ValueError:
        return None


def validate_fascia_oraria(fascia):
    """
    Valida fascia oraria
    
    Args:
        fascia: Stringa fascia ('12-15', '19-24', '12-24')
        
    Returns:
        True se valida, False altrimenti
    """
    from config import Config
    return fascia in Config.FASCE_ORARIE


def validate_ore(ore_str):
    """
    Valida e converte ore (decimal)
    
    Args:
        ore_str: Stringa ore
        
    Returns:
        float se valido, None altrimenti
    """
    if not ore_str:
        return None
    
    try:
        ore = float(ore_str)
        if ore < -24 or ore > 24:  # Range ragionevole
            return None
        return ore
    except ValueError:
        return None


def validate_telefono(telefono):
    """
    Valida formato telefono (italiano)
    
    Args:
        telefono: Stringa telefono
        
    Returns:
        True se valido, False altrimenti
    """
    if not telefono:
        return True  # Opzionale
    
    # Rimuovi spazi e trattini
    tel_clean = re.sub(r'[\s\-]', '', telefono)
    
    # Italiano: 10 cifre o +39 seguito da 10 cifre
    pattern = r'^(\+39)?[0-9]{9,10}$'
    return bool(re.match(pattern, tel_clean))


def validate_required_fields(data, required_fields):
    """
    Valida campi obbligatori in un dict
    
    Args:
        data: Dict con dati
        required_fields: Lista nomi campi obbligatori
        
    Returns:
        (bool, list): (is_valid, missing_fields)
    """
    missing = []
    
    for field in required_fields:
        if field not in data or not data[field]:
            missing.append(field)
    
    return len(missing) == 0, missing


def sanitize_string(text, max_length=None):
    """
    Sanitizza stringa input (rimuove whitespace extra)
    
    Args:
        text: Stringa da sanitizzare
        max_length: Lunghezza massima (opzionale)
        
    Returns:
        Stringa sanitizzata
    """
    if not text:
        return ""
    
    # Rimuovi whitespace multipli
    cleaned = ' '.join(text.split())
    
    # Trim
    cleaned = cleaned.strip()
    
    # Tronca se necessario
    if max_length and len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    
    return cleaned