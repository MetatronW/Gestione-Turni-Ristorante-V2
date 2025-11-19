
/**
 * Apre modal gestione turno (solo admin)
 * @param {number} idDipendente - ID dipendente
 * @param {string} data - Data formato YYYY-MM-DD
 * @param {string} nomeDipendente - Nome completo dipendente
 */
function openModalTurno(idDipendente, data, nomeDipendente) {
    document.getElementById('modalSubtitle').textContent = `${nomeDipendente} - ${data}`;
    document.getElementById('modalContent').innerHTML = `
        <p class="text-gray-600">Funzionalità modifica turno in sviluppo.</p>
        <p class="text-sm text-gray-500 mt-2">ID Dipendente: ${idDipendente}</p>
        <p class="text-sm text-gray-500">Data: ${data}</p>
    `;
    document.getElementById('modalTurno').classList.remove('hidden');
}

/**
 * Chiude modal turno
 */
function closeModalTurno() {
    document.getElementById('modalTurno').classList.add('hidden');
}

/**
 * Event listener per chiudere modal con ESC
 */
document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeModalTurno();
    }
});

/**
 * Event listener per chiudere modal cliccando fuori
 */
document.addEventListener('click', function(e) {
    const modal = document.getElementById('modalTurno');
    if (modal && e.target === modal) {
        closeModalTurno();
    }
});