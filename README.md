# Gestione Turni Ristorante

Applicazione web  per la gestione dei turni lavorativi in ambito ristorazione, con supporto multi-admin e calcolo automatico delle ore lavorate.

##  Caratteristiche

###  Funzionalità Principali

- **Dashboard Turni Settimanale** - Griglia visuale 7 giorni con codifica colori per fasce orarie
- **Report Ore Automatico** - Calcolo ore lavorate, straordinari e assenze con breakdown giornaliero
- **Gestione Ferie/Permessi** - Sistema di richiesta e approvazione con alert scadenze
- **Multi-Admin Support** - Gestione multipla amministratori con permessi equivalenti
- **Bacheca Avvisi** - Sistema comunicazioni interne con livelli di priorità
- **Primo Accesso Sicuro** - Cambio password obbligatorio al primo login

### Sicurezza e UX

- ✅ Autenticazione basata su sessioni Flask
- ✅ Validazione input client-side e server-side
- ✅ Hash password SHA-256 (migrabile a bcrypt)
- ✅ Responsive design (desktop/tablet/mobile)
- ✅ Flash messages animate per feedback utente
- ✅ Auto-inizializzazione database al primo avvio

---

## Tecnologie

### Backend
- **Python 3.9+** - Linguaggio principale
- **Flask 2.3.3** - Web framework
- **MySQL 8.0** - Database relazionale
- **mysql-connector-python** - Driver MySQL

### Frontend
- **HTML5** - Markup semantico
- **Tailwind CSS 2.2.19** - Framework CSS utility-first
- **JavaScript ES6+** - Interazioni dinamiche
- **Font Awesome 6.4.0** - Iconografia

### Architettura
- **Pattern MVC** - Separazione logica Model-View-Controller
- **Template Inheritance** - Jinja2 per riuso codice
- **Modular CSS/JS** - File separati per manutenibilità

---

---

##  Utilizzo

### Per Amministratori

#### Gestione Turni
1. Vai su **Inserisci Turni**
2. Seleziona settimana e assegna fasce orarie
3. Salva modifiche (validazione automatica conflitti)

#### Gestione Dipendenti
1. Vai su **Dipendenti**
2. Aggiungi nuovi utenti (admin o dipendente)
3. Modifica dati esistenti o disattiva account

#### Approvazione Ferie
1. Vai su **Ferie/Permessi**
2. Visualizza richieste in attesa
3. Approva/Rifiuta con un click

#### Report Ore
1. Vai su **Report Ore**
2. Visualizza ore per dipendente con badge colorati
3. Aggiungi straordinari/assenze via modal

### Per Dipendenti

#### Visualizza Turni
1. Dashboard mostra automaticamente i propri turni
2. Naviga settimane con frecce prev/next

#### Richiedi Ferie
1. Vai su **Ferie/Permessi**
2. Click su **Nuova Richiesta**
3. Compila form (date + tipo + motivo)
4. Attendi approvazione admin

#### Visualizza Avvisi
1. Vai su **Avvisi**
2. Leggi comunicazioni aziendali

---