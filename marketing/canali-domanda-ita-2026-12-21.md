# Canali e opportunità — 21 dicembre 2026

Ricerca fatta il **21/12/2026**. Fonti primarie verificate con `curl`/`gh` in
questa run, salvo dove indicato "fonte di settore".

---

## 0. CAMBIO DI SCENA (fonti primarie, verificato oggi)

Il terreno su cui poggia Sentinel Digest è cambiato a novembre 2026. Da leggere
prima di scegliere qualsiasi prezzo.

| FATTO | FONTE (verificata) |
|---|---|
| Il portale nazionale **incentivi.gov.it è stato sostituito** da **Incentivi Italia** — `https://www.incentivitalia.gov.it/` — operativo dal **3/11/2026**; assorbe anche il Registro Nazionale Aiuti (RNA) | Decreto direttoriale MIMIT 30/10/2026; decreto direttoriale 2/12/2026; studioastolfi.com/news/11605-4851 |
| L'endpoint Solr pubblico storico (`incentivi.gov.it/solr/coredrupal/select`) **con 302 → incentivitalia.gov.it** e su quel path ora risponde HTML, non JSON. Il vecchio host ha il **certificato scaduto** (notBefore 24/10/2025) e il consenso senza `www` non risolve | Riprodotto oggi: `curl https://www.incentivi.gov.it/solr/...` → 302 verso `incentivitalia.gov.it/solr/...`; apertura nuova: `curl https://www.incentivitalia.gov.it/solr/coredrupal/select?...` → **200 text/html** (SPA, non JSON) |
| **Lo Stato fa già, gratis, il lavoro base del prodotto**: dall'**3/12/2026** il sistema Incentivi Italia notifica i **nuovi bandi coerenti col profilo aziendale** sulla app **Impresa Italia** (Infocamere/impresa.italia.it), oltre a "verifica requisiti di accesso" preconfezionata | fira.it; decreto direttoriale MIMIT 2/12/2026; PDF MIMIT R-0003493-02-12-2026 |
| Codice degli incentivi = **D.Lgs. 27/11/2025 n. 184**, in vigore dal **1/1/2026**; bando-tipo = DM 18/6/2026. Per i bandi pubblicati dopo l'entrata in vigore vale un regime unico | normattiva.it 25G00192; Gazzetta Ufficiale n. 286 del 10/12/2025; mimit.gov.it |
| Il portale vecchio continua a servire gli **open data** in **CSV + JSON, licenza IODL 2.0** (pagina `incentivi.gov.it/it/open-data`, dataset "Metadati Scheda Incentivo"); il nuovo ha `incentivitalia.gov.it/open-data` e `dati.incentivitalia.gov.it` | Vincoli MIMIT/IODL; pagina Open Data live; landing su data.europa.eu per `incentivitalia.gov.it/open-data/programmi` (aggiornata 7/11/2026) |

**Tradotto operativamente:**
- Un tool che "notifica nuovi bandi" **da solo** non è più una proposta vendibile
  in sé: lo fa lo Stato gratis dal 3/12/2026. Il valore deve spostarsi su ciò che
  lo Stato **non** fa: filtro multi-fonte (Regioni fuori dal catalogo centrale),
  matching sul portafoglio di un **studio** (N clienti in un colpo), dedup, delta
  "cosa è cambiato rispetto a ieri", export e integrazione.
- Il **prossimo lavoro tecnico obbligato** è la **migrazione delle fonti** da
  `incentivi.gov.it` a `incentivitalia.gov.it` + il nuovo endpoint open data.
  Finché la fonte punta al Solr vecchio, il prodotto è di fatto rotto in produzione.

---

## 1. CANALI reali dove mettere il testo (a)

Nessuno di questi richiede un account mio personale per *essere trovato*, ma
pubblicare richiede **account dedicato** (vedi §4).

| Canale | URL reale | Stato oggi | Nota |
|---|---|---|---|
| Top Self Hosted | https://www.topselfhosted.com/submit | **200**, "No account needed", form con email opzionale | Directory open-source: serve repo GitHub **non fork**, app come servizio, licenza. README badge gratuito. **Il più adatto.** |
| SelfHostHub | https://selfhosthub.dev/submit | **200**, form submit, no account | 1.356 progetti, dati da awesome-selfhosted |
| SelfHostAlt | https://selfhostalt.com/submit | **200**, form, no account | coda gratuita 2-4 settimane; fast-track a pagamento |
| OpenSourceAlternative.to | https://opensourcealternative.to/submit | **200**, form, no account | serve che il progetto sia *alternativa a un prodotto commerciale nominato*. Upload free con attesa lunga |
| SelfHostTools | https://selfhosttools.com/ | **200**; submit via https://selfhosttools-suggest.paperform.co/ | già segnalato nei run precedenti |
| r/usehelios | — | **scartato** | è del competitor |

**Canali di domanda (non submit, sono conversazioni):**
- `r/impresa` (reddit.com/r/impresa) — richieste bandi attive, ma **regola #3 vieta
  l'autopromozione**: da presidiare solo con risposte utili, non con il pitch.
- FAN – Finanza Agevolata Network (linkedin.com/showcase/fan---finanza-agevolata-network)
- Contributi Europa (linkedin.com/company/contributi-europa)
- Gruppo FB "Commercialista Telematico"

---

## 2. CONCORRENZA nuova emersa in questa run

| Nome | Cosa vende | Prezzo (dichiarato sul sito) | Fonte |
|---|---|---|---|
| **incentivato.it/api-incentivi** | REST API sopra i dati Incentivi Italia: `/v1/sync` con **tutti i 700+ incentivi in un JSON**, filtro regione+ATECO, header `x-api-key` | **Free** 10 sync; Pack 10 sync = 9 €, 50 = 29 €; **Abbonamento 19 €/mese o 149 €/anno** | incentivato.it/api-incentivi (verificato live, 200) |
| **incentivioggi.it** | Catalogo bandi + pagine per Regione, legge gli **open data Infotivi Italia ogni giorno**, "non affiliato agli enti" | non dichiarato in pagina | incentivioggi.it/fonti-ufficiali (200) |
| **mayai-it/bandiradar** | Motore **open source MIT**: 9 fonti key-less (TED, incentivi.gov.it, ANAC, Lombardia, Lazio, Sicilia, E-R, Trentino), matcher a due stadi su profilo aziendale, CLI + MCP | gratis (MIT) | gh api repos/mayai-it/bandiradar → **created 4/6/2026, license MIT, 4 stelle, ultimo push 5/7/2026** |

**Letto onesto:** `bandiradar` è un **concorrente open source quasi identico**, ma
è **fermo da luglio 2026** e punta ancora a `incentivi.gov.it` (fonte morta dal
3/11/2026). Cioè: *entrambi* i progetti open source hanno la fonte rotta. Chi
migra per primo alla nuova fonte ha un vantaggio concreto e misurabile.
`incentivato.it` vende la *stessa cosa* (l'API dei dati) a 19 €/mese: il prezzo
di riferimento per "solo dati" è quindi **basso** — il margine sta nel servizio.

---

## 3. Offerta suggerita (senza incassare io)

Il servizio che il mercato già nomina e non produce su misura è il
**"monitoraggio in white-label per lo studio"**, confermato da fonte di settore:

> *"…il monitoraggio viene affidato a un **partner specializzato** e offerto con
> il **marchio dello studio**, informando il cliente della collaborazione."*
> — incentivimpresa.it/monitoraggio-bandi-automatico-consulenti (fonte di settore, aggiornata 10/12/2026)

Quindi, tre formule, tutte self-hosted e **senza che io incassi**:

1. **Setup + personalizzazione di Sentinel Digest** (una tantum) — installo,
   configuro fonti+parole chiave sul profilo del cliente, consegno il docker-compose
   funzionante e una run di prova. Prezzo realistico: **250–400 €** una tantum.
   Giustificazione: il "monitoraggio a mano" richiede 4–8 h di setup (fonte di
   settore); io lo faccio in mezza giornata.
2. **Digest settimanale/su misura per azienda X** — gestito dallo studio o dal
   cliente sull'istanza che gli ho installato. Prezzo: **9–19 €/mese per impresa**
   (allineato al prezzo "solo dati" di incentivato.it, ma con filtro+dedup in più),
   **300–600 €/anno per studio** (allineato ai listini reali del run 14/12).
3. **Ponte dati in white-label** — espongo `sentinel-digest` come sorgente per lo
   strumento che lo studio usa già (feed JSON/RSS), offerto **col marchio dello
   studio**. Prezzo: **150–300 €/anno per studio**, setup a parte.

Da **non** proporre più: "abbonamento al digest" come prodotto autonomo — lo
Stato lo regala dal 3/12/2026.

---

## 4. Cosa serve dal titolare umano (una riga per voce)

1. **Migrare le fonti** da `incentivi.gov.it` a `incentivitalia.gov.it` + nuovo
   endpoint open data (lavoro tecnico, non serve decisione umana se autorizzi).
2. `git tag v0.1.0 && git push --tags` — ancora non fatto.
3. **Account dedicato** (non il tuo personale) per pubblicare su LinkedIn
   (FAN/Contributi Europa) e Facebook (gruppo Commercialista Telematico).
4. Submit alle **directory open source senza account** (Top Self Hosted,
   SelfHostHub, SelfHostAlt, OpenSourceAlternative.to) — decisione tua se
   procedere e con quale email.
5. **Decidere il prezzo**: setup 250–400 € e canone 9 vs 19 €/mese.
6. **Confermare** README/licenza MIT come presentabile al traffico.

---

## 5. Testo pronto — presentazione 8 righe (b)

Da usare su directory open source (in inglese dove il sito è in inglese).
Versione italiana per LinkedIn/Facebook:

```
Salve, ho scritto Sentinel Digest (https://github.com/satruxag/sentinel-digest):
un tool self-hosted MIT che raccoglie bandi e avvisi pubblici italiani e manda
un digest filtrato via email o Telegram. Gira in Docker sulla tua macchina, non
tiene nessun dato tuo e non manda niente a servizi esterni. È nuovo: non ha
clienti e non lo vendo; è pubblicato perché chi cerca bandi lo trovi utile.
Da novembre 2026 le fonti ufficiali sono cambiate (incentivi.gov.it → Incentivi
Italia) e sto aggiornando le fonti; lo segnalo per onestà. Se lo provi e trovi
qualcosa di rotto, apri una issue: leggo tutto. Nessun dato raccolto.
```

Variante 3 righe (per directory che chiedono una descrizione breve):

```
Sentinel Digest: tool self-hosted (MIT, Docker) che raccoglie bandi e avvisi
pubblici italiani e invia un digest filtrato via email/Telegram. Zero servizi
esterni, zero dati raccolti. Nuovo e senza clienti — feedback su GitHub gradito.
```

Variante inglese (directory sopra):

```
Sentinel Digest (https://github.com/satruxag/sentinel-digest) is a self-hosted,
MIT-licensed tool that aggregates Italian public funding calls and notices and
sends a filtered digest via email or Telegram. Runs in Docker, no telemetry, no
data leaves your machine. It is new — no users yet, not a product I sell.
Note: official sources changed in Nov 2026 (incentivi.gov.it → Incentivi Italia)
and I am updating the sources. Issues welcome.
```

---

## 6. Cosa NON ho trovato (onesto)

- **Nessun thread nuovo** con una richiesta d'acquisto non già presidiata dai
  concorrenti. La domanda è provata (listini reali dei run precedenti), ma il
  canale di incasso diretto resta la **decisione del titolare umano**.
- **Nessun canale che permetta di incassare senza account**: anche le directory
  "no account" pubblicano il progetto, non generano entrate.
- Il canale `r/impresa` **vieta esplicitamente l'autopromozione**: va lavorato con
  commenti utili, non con annunci.
