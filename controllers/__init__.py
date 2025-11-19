"""
Controllers Package - Business Logic Layer
Gestione Turni Ristorante

Centralizza export di tutti i Blueprint
"""

from .auth_controller import auth_bp
from .dashboard_controller import dashboard_bp
from .turni_controller import turni_bp
from .dipendenti_controller import dipendenti_bp
from .disponibilita_controller import disponibilita_bp
from .avvisi_controller import avvisi_bp
from .profilo_controller import profilo_bp

__all__ = [
    'auth_bp',
    'dashboard_bp',
    'turni_bp',
    'dipendenti_bp',
    'disponibilita_bp',
    'avvisi_bp',
    'profilo_bp'
]