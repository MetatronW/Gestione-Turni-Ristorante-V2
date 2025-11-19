// Logica JS per l'interazione con il calendario ferie

/**
 * Apre modal nuova richiesta ferie/permesso
 */
function openModalRichiesta() {
    document.getElementById('modalRichiesta').classList.remove('hidden');
    
    // Imposta data minima ad oggi
    const oggi = new Date().toISOString().split('T')[0];
    const dataInizio = document.querySelector('input[name="data_inizio"]');
    const dataFine = document.querySelector('input[name="data_fine"]');
    
    if (dataInizio) dataInizio.min = oggi;
    if (dataFine) dataFine.min = oggi;
}

/**
 * Chiude modal richiesta
 */
function closeModalRichiesta() {
    document.getElementById('modalRichiesta').classList.add('hidden');
}

/**
 * Event listeners
 */
document.addEventListener('DOMContentLoaded', function() {
    // Chiudi modal con ESC
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeModalRichiesta();
        }
    });
    
    // Chiudi modal cliccando fuori
    const modal = document.getElementById('modalRichiesta');
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                closeModalRichiesta();
            }
        });
    }
    
    // Validazione form richiesta
    const formRichiesta = document.querySelector('#modalRichiesta form');
    if (formRichiesta) {
        formRichiesta.addEventListener('submit', function(e) {
            const dataInizio = new Date(document.querySelector('input[name="data_inizio"]').value);
            const dataFine = new Date(document.querySelector('input[name="data_fine"]').value);
            
            // Valida che data fine sia >= data inizio
            if (dataFine < dataInizio) {
                e.preventDefault();
                alert('La data di fine deve essere successiva o uguale alla data di inizio');
                return false;
            }
            
            // Valida che non siano nel passato
            const oggi = new Date();
            oggi.setHours(0, 0, 0, 0);
            
            if (dataInizio < oggi) {
                e.preventDefault();
                alert('Non puoi richiedere ferie per date passate');
                return false;
            }
        });
    }
    
    // Sincronizza data fine con data inizio
    const dataInizioInput = document.querySelector('input[name="data_inizio"]');
    const dataFineInput = document.querySelector('input[name="data_fine"]');
    
    if (dataInizioInput && dataFineInput) {
        dataInizioInput.addEventListener('change', function() {
            // Imposta data fine minima = data inizio
            dataFineInput.min = this.value;
            
            // Se data fine è precedente, aggiornala
            if (dataFineInput.value && dataFineInput.value < this.value) {
                dataFineInput.value = this.value;
            }
        });
    }
    
    // Conferma approvazione/rifiuto (admin)
    const btnApprova = document.querySelectorAll('button[type="submit"]');
    btnApprova.forEach(btn => {
        const form = btn.closest('form');
        if (form && form.action.includes('approva-assenza')) {
            form.addEventListener('submit', function(e) {
                const azione = this.querySelector('input[name="azione"]').value;
                const messaggio = azione === 'approva' 
                    ? 'Confermi approvazione della richiesta?' 
                    : 'Confermi rifiuto della richiesta?';
                
                if (!confirm(messaggio)) {
                    e.preventDefault();
                    return false;
                }
            });
        }
    });
});