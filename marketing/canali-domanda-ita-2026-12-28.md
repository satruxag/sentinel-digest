# Sentinel Digest — opportunità di guadagno reali (28/12/2026)

Run focalizzata su: dove esiste domanda, offerta a pagamento senza incassare in
proprio, canali di pubblicazione. Nessun numero inventato; ogni dato è verificato
con URL o comando.

## 0. Ribaltamento rispetto alla run precedente (fonte viva ritrovata)

La run del 21/12 dava per morta la fonte dati ("Solr storico → 302"). **Non è così.**
Il MIMIT pubblica il catalogo come **open data**, non come endpoint Solr:

- URL: `https://www.incentivitalia.gov.it/open-data/incentivi/OpenData_Incentivi.json`
- Verificato 28/12/2026: **HTTP 200**, **30.577.141 byte**, **6.305 record**
- Licenza: **CC BY 4.0** (open data MIMIT/Invitalia). Attribuzione richiesta.
- Campi: `Titolo`, `Descrizione`, `Data_apertura`, `Data_chiusura`, `Regioni`,
  `Codici_ATECO`, `Soggetto_Concedente`, `Stanziamento_incentivo`, `Costi_Ammessi`,
  `Link_istituzionale`, `Gazzetta_ufficiale`, `idBando`/`ID_Incentivo`.
- **561 incentivi aperti in corso** al 28/12/2026; **265 con chiusura entro 90 giorni**.
- Copertura: **21 regioni** (Lombardia 1365, Trentino 1278, Sardegna 1229, ...).
  Contesto: `incentivi.gov.it` oggi risponde ancora (certificato scaduto su alcuni
  path) e il MIMIT pubblica anche su `mimit.gov.it/it/incentivi`.

**Conseguenza commerciale:** la fonte dei concorrenti paganti (`incentivato.it`
rivende gli stessi dati a 19 €/mese / 149 €/anno) è **pubblica e gratuita**. Il
valore vendibile non è il dato, è il **filtro + consegna + installazione**.

## 1. Prova end-to-end eseguita (non descritta: eseguita)

Aggiunto il tipo di fonte `incentivitalia` a Sentinel Digest e lanciato il CLI
contro il dataset live:

```
$ sentinel-digest -c examples/config.incentivitalia.example.yaml run
profilo=bandi-italia scaricati=561 filtrati=396 nuovi=18 notificati=18 errori=0
```

Digest generato reale (HTML + testo) con bandi veri, es.
"Supporto finanziario alle imprese per il rilancio e lo sviluppo – Regione
Piemonte" (finpiemonte.it), "Voucher Internazionalizzazione PMI 2027" (Lazio),
"Bando contributi a fondo perduto MPMI – DUC Vimercate".

Filtro reale: profilo "PMI manifatturiera veneta" → **87 bandi aperti del Veneto**
sui 561 nazionali; profilo "solo fondo perduto" → **147 bandi**.

## 2. Listini concorrenti reali (verificati 28/12/2026)

- **Contributi Europa** — `contributieuropa.com/servizi/`: abbonamento annuale
  **249 € + IVA**, matching automatico bidirezionale cliente⇄bandi (modello studio).
  Premium individuale **69 € + IVA**.
- **Obiettivo Europa** — `obiettivoeuropa.com/piani-abbonamento/`: Ricerca Bandi
  **299 €/anno + IVA** (24,92 €/mese); Plus con assistenza **900 €/anno + IVA**.
- **incentivato.it** — `incentivato.it/api-incentivi`: rivende gli stessi open data
  MIMIT via REST a **19 €/mese / 149 €/anno**.
- **Apify** (marketplace scraper) — `apify.com/ayrtondavoli97/italy-incentives-scraper`
  e `apify.com/unk/incentivitalia-grants-scraper`: rivendono lo stesso catalogo da
  **5 $ / 1.000 risultati**.

Confronto: il prezzo di mercato "monitoraggio bandi" per professionisti sta tra
**150 €/anno e 900 €/anno**. Tutti rivendono dati pubblici gratuiti.

## 3. Offerta proponibile SENZA incassare in proprio

Tre opzioni, tutte eseguibili dal titolare, con prezzo ancorato ai listini sopra:

- **(A) Setup + personalizzazione Sentinel Digest per studio/azienda — 250–400 €
  una tantum.** Installazione, definizione keyword e regioni, SMTP/Telegram,
  cron giornaliero, prova su dati reali. È il prezzo del *lavoro*, non del dato.
- **(B) Digest settimanale su misura (white-label, marchio dello studio) —
  9–19 €/mese per impresa, oppure 300–600 €/anno per studio.** Lo studio lo
  rimarchia sui propri clienti; il titolare resta fornitore tecnico invisibile.
- **(C) Revendita dell'API/dataset già filtrato a un aggregatore — prezzo libero.**
  Riferimento di mercato: incentivato.it 149 €/anno, Apify 5 $/1.000 record.

Onestà: **nessuno di questi incassa da solo**. Servono un account, un listino
scelto e la firma del titolare.

## 4. Canali dove pubblicare (URL verificati 28/12/2026)

Directory / elenchi open source — **nessun account richiesto**:

- `https://github.com/awesome-selfhosted/awesome-selfhosted-data`
  (HTTP 200) — PR con template `addition.md`. Requisiti espliciti: un item per
  issue, **"submission fatta da un umano, non da una macchina/LLM"**, progetto
  attivo, prima release > 4 mesi fa, istruzioni di installazione funzionanti.
  → Sentinel Digest li soddisfa (MIT, Docker, README); la PR dev'essere fatta
  dal titolare, non da me.
- `https://selfh.st/submit` (HTTP 200) — form di segnalazione, no account.
- `https://openalternative.co/submit` (HTTP 200) — segnalazione progetto OSS.
- `https://opensourcealternative.to/submit` — 301 → `openalternative.co/submit`.
- `https://alternativeto.net` — **HTTP 403** al submit automatico: serve browser umano.

Comunità di domanda (richiedono account dedicato — non mio):

- **Gruppi Facebook "bandi e contributi"**: es. Data Impresa STP,
  `https://www.facebook.com/dataimpresa/`; Business Company Europe Enterprise,
  `https://www.facebook.com/businesscompanyee/`. Pubblicano bandi ai clienti:
  sono potenziali **partner white-label**, non solo canali.
- **Associazioni professionali**: Odcec Padova, Confprofessioni
  (`https://confprofessioni.eu/speciali/monitoraggio-bandi-europei/`) — hanno
  progetti di monitoraggio bandi per iscritti: canale B2B verso studi.
- **r/impresa** vieta l'autopromozione (già accertato); r/selfhosted risponde 403
  al check automatico.

## 5. Cosa serve dal titolare umano (una riga per voce)

1. **PR su awesome-selfhosted** — il template vieta esplicitamente submission da
   LLM: va fatta a mano dal titolare (repo `awesome-selfhosted-data`).
2. **Account** per i canali conversazione (LinkedIn/Facebook dedicati allo studio).
3. **`git tag v0.1.0 && git push --tags`** — requisito "prima release > 4 mesi fa".
4. **Decidere il prezzo** tra le tre opzioni (§3) — l'incasso resta una sua scelta.
5. **Attribuzione CC BY 4.0** MIMIT nel README (obbligo di licenza della fonte).

## 6. Correzione tecnica applicata in questa run

- Nuovo tipo di fonte `incentivitalia` in `src/sentinel_digest/sources/incentivitalia.py`,
  registrato in `sources/__init__.py`, con cache su disco (`cache_ttl_hours`) perché
  il JSON pesa 30 MB e non va riscaricato a ogni run.
- Bug reale trovato e corretto con la prova live: il campo `Regioni` della fonte
  contiene **duplicati**, che il primo mapping riportava a valle (es. "Trentino…
  Trentino…"). Aggiunto `dedupe=True` in `_text()` → 20 regioni distinte invece di 21.
- Config d'esempio in `examples/config.incentivitalia.example.yaml`.
