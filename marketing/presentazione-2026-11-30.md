# Testo di presentazione — 2026-11-30 (max 8 righe)

Uso: da incollare in un commento di risposta ai thread su r/impresa e
r/commercialisti (è la risposta diretta alla domanda "lo usereste/paghereste?"),
oppure come presentazione per la rete di consulenti finanza agevolata su LinkedIn.
Onesto per costruzione: nuovo, MIT, self-hosted, non raccoglie dati.

---

Buongiorno, leggo la stessa domanda da mesi e ho provato a risolverla per me.
Ho scritto un tool **open source (licenza MIT)** che gira sul tuo server: legge
bandi e avvisi pubblici da fonti pubbliche, li filtra con le **tue** parole
chiave e ti manda un digest via email o Telegram. **Nessun servizio esterno e
nessun dato che esce dalla tua macchina** — la config e i risultati restano tuoi.
È **nuovo** e senza clienti: lo sto usando con le fonti di esempio mentre aggiungo
quelle regionali e delle Camere di Commercio, che il catalogo nazionale non copre.
Se gestisci uno studio e vuoi provarlo su un cliente, l'installazione la faccio io
e la configuro sulle tue fonti: poi la macchina è tua e resta tua.
Codice e README: https://github.com/satruxag/sentinel-digest

---

## Variante breve (3 righe, per Telegram/commento)

Tool open source MIT, **self-hosted**: raccoglie bandi e avvisi pubblici, filtra
con le tue parole chiave, manda un digest via email/Telegram. Nessun dato esce
dalla tua macchina. È nuovo e senza clienti; se gestisci uno studio posso
installarlo e configurarlo sulle tue fonti: https://github.com/satruxag/sentinel-digest

## Campi per le directory open source (se richiesti)

- Nome: Sentinel Digest
- Licenza: MIT
- Linguaggio: Python 3 (solo stdlib; PyYAML opzionale)
- Tipo: self-hosted CLI / scheduled job
- Cosa fa: RSS/HTML → filtro a parole chiave → dedup (UID stabile) → notifica
- Canali di notifica: SMTP, Telegram, Slack, Discord, webhook, file
- Categoria directory: Feed Readers / Automation / Self-hosting monitoring
- Repo: https://github.com/satruxag/sentinel-digest
- Nota per i maintainer: nessun account richiesto, nessuna telemetria, nessuna
  chiamata a servizi di terze parti in fase di run.
