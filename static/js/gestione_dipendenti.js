/*    GESTIONE_DIPENDENTI.JS - CRUD dipendenti e admin */

/**
 * Apre modal per nuovo utente
 */
function openModalNuovo() {
    document.getElementById('modalTitle').textContent = 'Nuovo Utente';
    document.getElementById('formUtente').action = '/aggiungi-dipendente';
    document.getElementById('formUtente').reset();
    document.getElementById('passwordField').style.display = 'block';
    document.getElementById('modalUtente').classList.remove('hidden');
    toggleDipendenteFields();
}

/**
 * Apre modal per modifica utente esistente
 * @param {number} idUser - ID utente da modificare
 */
function openModalModifica(idUser) {
    // TODO: Implementazione completa con caricamento dati via AJAX
    // Per ora mostra alert placeholder
    alert('Funzione modifica in sviluppo. ID: ' + idUser);
    
    // Implementazione futura:
    //  Fetch dati utente via AJAX
    //  Popola form con dati esistenti
    // Cambia action form a /modifica-dipendente/<id>
    //  Nascondi campo password (opzionale)
    //  Apri modal
}

/**
 * Chiude modal utente
 */
function closeModal() {
    document.getElementById('modalUtente').classList.add('hidden');
}

/**
 * Mostra/nasconde campi dipendente in base al ruolo
 */
function toggleDipendenteFields() {
    const ruolo = document.getElementById('ruoloSistema').value;
    const dipendenteFields = document.getElementById('dipendenteFields');
    
    if (dipendenteFields) {
        dipendenteFields.style.display = ruolo === 'dipendente' ? 'block' : 'none';
    }
}

/**
 * Conferma eliminazione utente
 * @param {number} idUser - ID utente da eliminare
 * @param {string} nome - Nome completo utente
 */
function confirmDelete(idUser, nome) {
    if (confirm(`Confermi eliminazione di ${nome}?`)) {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = `/elimina-dipendente/${idUser}`;
        document.body.appendChild(form);
        form.submit();
    }
}

/**
 * Event listeners
 */
document.addEventListener('DOMContentLoaded', function() {
    // Inizializza visibilità campi dipendente
    toggleDipendenteFields();
    
    // Chiudi modal con ESC
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            closeModal();
        }
    });
    
    // Chiudi modal cliccando fuori
    const modal = document.getElementById('modalUtente');
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                closeModal();
            }
        });
    }
    
    // Validazione form
    const form = document.getElementById('formUtente');
    if (form) {
        form.addEventListener('submit', function(e) {
            const ruolo = document.getElementById('ruoloSistema').value;
            const password = document.querySelector('input[name="password"]');
            
            // Valida password per nuovi utenti
            if (password && password.style.display !== 'none') {
                if (password.value.length < 6) {
                    e.preventDefault();
                    alert('La password deve contenere almeno 6 caratteri');
                    return false;
                }
            }
            
            // Valida email
            const email = document.querySelector('input[name="email"]').value;
            if (!email.includes('@')) {
                e.preventDefault();
                alert('Email non valida');
                return false;
            }
        });
    }
});