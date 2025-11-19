/*    ORE_LAVORATE.JS - Gestione report ore e modal ore extra */

/**
 * Mostra/nasconde breakdown giornaliero
 * @param {number} index - Indice riga dipendente
 */
function showDettaglio(index) {
    const row = document.getElementById(`dettaglio-${index}`);
    if (row) {
        row.classList.toggle('hidden');
    }
}

/**
 * Apre modal aggiungi ore extra (solo admin)
 * @param {number} idDipendente - ID dipendente
 * @param {string} nomeDipendente - Nome completo dipendente
 */
function openModalOreExtra(idDipendente, nomeDipendente) {
    document.getElementById('modalOreExtraSubtitle').textContent = nomeDipendente;
    document.getElementById('formOreExtra').action = `/aggiungi-ore-extra/${idDipendente}`;
    document.getElementById('modalOreExtra').classList.remove('hidden');
}

/**
 * Chiude modal ore extra
 */
function closeModalOreExtra() {
    document.getElementById('modalOreExtra').classList.add('hidden');
    document.getElementById('formOreExtra').reset();
}

/**
 * Event listener per chiudere modal con ESC
 */
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        const modal = document.getElementById('modalOreExtra');
        if (modal && !modal.classList.contains('hidden')) {
            closeModalOreExtra();
        }
    }
});

/**
 * Event listener per chiudere modal cliccando fuori
 */
document.addEventListener('click', function(e) {
    const modal = document.getElementById('modalOreExtra');
    if (modal && e.target === modal) {
        closeModalOreExtra();
    }
});

/**
 * Validazione form ore extra
 */
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('formOreExtra');
    if (form) {
        form.addEventListener('submit', function(e) {
            const ore = parseFloat(document.querySelector('input[name="ore"]').value);
            const motivo = document.querySelector('textarea[name="motivo"]').value.trim();
            
            if (ore <= 0) {
                e.preventDefault();
                alert('Le ore devono essere maggiori di 0');
                return false;
            }
            
            if (motivo.length < 5) {
                e.preventDefault();
                alert('Il motivo deve contenere almeno 5 caratteri');
                return false;
            }
        });
    }
});