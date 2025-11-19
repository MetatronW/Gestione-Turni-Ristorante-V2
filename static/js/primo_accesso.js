/*    PRIMO_ACCESSO.JS - Validazione cambio password primo accesso */

/**
 * Validazione form cambio password
 */
document.addEventListener('DOMContentLoaded', function() {
    const form = document.querySelector('form');
    
    if (form) {
        form.addEventListener('submit', function(e) {
            const nuovaPassword = document.getElementById('nuova_password').value;
            const confermaPassword = document.getElementById('conferma_password').value;
            
            // Verifica lunghezza minima
            if (nuovaPassword.length < 6) {
                e.preventDefault();
                alert('La password deve contenere almeno 6 caratteri');
                return false;
            }
            
            // Verifica corrispondenza password
            if (nuovaPassword !== confermaPassword) {
                e.preventDefault();
                alert('Le password non coincidono!');
                return false;
            }
            
            return true;
        });
    }
    
    // Feedback visivo in tempo reale
    const confermaInput = document.getElementById('conferma_password');
    const nuovaInput = document.getElementById('nuova_password');
    
    if (confermaInput && nuovaInput) {
        confermaInput.addEventListener('input', function() {
            if (this.value.length > 0) {
                if (this.value === nuovaInput.value) {
                    this.style.borderColor = '#16a34a'; // Verde
                } else {
                    this.style.borderColor = '#dc2626'; // Rosso
                }
            } else {
                this.style.borderColor = '#d1d5db'; // Grigio default
            }
        });
    }
});