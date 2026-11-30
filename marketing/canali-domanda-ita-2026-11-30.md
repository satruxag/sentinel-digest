# Canali e domanda — settimana 2026-11-30

Novità di questa settimana: (1) trovato un **thread Reddit r/impresa con domanda
esplicita e aperta** ("paghereste un abbonamento?") che prova che il problema è
sentito e che il titolare non ha ancora una risposta pronta; (2) ricostruita la
**filiera dati reale del mercato**: TUTTI i concorrenti italiani (Incentivato,
Veryfy, TrovaIncentivi, Fondi&Bandi, BandiRadar) girano sopra **un'unica fonte
ufficiale gratuita**, incentivi.gov.it (open data IODL 2.0, JSON+CSV) — questo
è il fatto che cambia il posizionamento; (3) verificato uno **scenario di
domanda "verticale"** (studi di commercialisti / consulenti finanza agevolata)
dove l'offerta self-hosted ha un vantaggio reale e difendibile.

## 1) Domanda diretta e misurata: thread r/impresa

Fonte: https://www.reddit.com/r/impresa/comments/1x54ag5/chi_gestisce_una_pmi_come_scopre_i_bandi_a_cui/
(stato: reachable via search; 403 su fetch diretto da IP datacenter — normale)

Autore = sviluppatore che sta costruendo esattamente lo stesso prodotto e chiede
"paghereste un piccolo abbonamento o dovrebbe essere gratis?". Risposte reali
nel thread:
- "ci sono consulenti che fanno questo di lavoro" (commercialista di finanza agevolata)
- "quello che stai sviluppando c'è già ed è CONTRIBUTI EUROPA"
- "in Italia in genere non accedono a bandi perché l'imprenditore medio non
  investe... solo a fronte di contributi > 60% MINIMO"
- un altro utente: "è un topic che mi interessa... ho sentito più volte, da
  imprenditori e associazioni di categoria, della necessità di un supporto così"
- un terzo si è offerto di **collaborare/parlare** con l'autore.

Lettura onesta: il problema è sentito, MA il pagamento spontaneo da parte della
PMI media è dubbio (il vero pagante è chi ha un interesse economico nel far
partire la pratica: consulente/commercialista). Questo conferma la direzione
"strumento per lo studio/consulente", non "abbonamento al PMI".

## 2) Thread r/commercialisti: la domanda B2B è letterale

Fonte: https://www.reddit.com/r/commercialisti/comments/1wn3ov2/automatizzato_la_ricerca_bandi_per_i/
Autore (non commercialista, lavora con due studi) ha costruito un digest
settimanale: "per ogni bando: quali dei tuoi clienti possono fare domanda e fino
a quando", incrocio su ATECO/sede/forma giuridica/dipendenti.
Domande poste al sub: "un recap settimanale lo usereste? servizio interno o da
rivendere ai clienti?" — e offre **2-3 mesi gratis** per farsi provare i due studi.
Reazioni reali:
- "altro bandosubito, provo io"
- osservazione chiave: il problema vero è **a valle** (il cliente non fa domanda
  perché deve anticipare) + **anagrafica ATECO vecchia** negli studi fa saltare il match.

Lettura: la domanda B2B (studio di commercialisti) esiste ed è già in fase di
test da parte di terzi. Il collo di bottiglia NON è trovare i bandi (è gratis,
dati aperti), è **pulire/mantenere l'anagrafica clienti e incrociarla** — un
lavoro di setup, non un abbonamento software.

## 3) Il fatto che cambia il posizionamento: un'unica fonte ufficiale, gratis

TUTTI i concorrenti italiani leggono la stessa fonte primaria di Stato:
- incentivi.gov.it → sezione Open Data, licenza **IODL 2.0**, formato **JSON + CSV**
  (https://www.incentivi.gov.it/it/open-data ; pagina metadati:
  https://www.incentivi.gov.it/sites/default/files/2024-01/Metadati_Scheda_Incentivo_1.pdf)
  Campi: ID_Incentivo, Titolo, Descrizione, Obiettivo_Finalita, Data_apertura,
  Data_chiusura, Dimensioni, Tipologia_Soggetto, Soggetto_Concedente, Regioni,
  spesa_ammessa, Link_istituzionale, Data_ultimo_aggiornamento.
- Il portale ha anche un **endpoint Solr pubblico** (confermato da
  https://github.com/orgs/dataciviclab/discussions/213: "Accesso: Solr endpoint
  pubblico + download open data", ~5311 schede).
- Nota tecnica importante: dalla nostra macchina incentivi.gov.it **non risponde**
  (DNS ok → 94.86.69.151, ma TLS/connect time-out). Coerente con quanto riporta
  il progetto bandiradar (https://github.com/mayai-it/bandiradar/docs/coverage-map.md):
  "the endpoint geo-blocks datacenter/extra-EU IPs at connect; relay source in
  infra/vercel-relay/". Conseguenza: chi self-hosta su VPS datacenter serve un
  relay/IP residenziale; chi gira su casa/ufficio no. Va scritto nel README.

Concorrenti e prezzi (tutti sopra la stessa fonte, letti dalle loro pagine):
- **Incentivato** (incentivato.it) — monitoraggio **da 15 €/mese**; API: free 10
  sync, Pack 10 = 9 €, Mensile 19 €/mese, Annuale 149 €/anno (sync giornaliero coperto).
- **TrovaIncentivi** (trovaincentivi.it) — ricerca gratis, abbonamento per alert.
- **Veryfy** (veryfy.eu) — catalogo bandi + report a 19 €/49 € one-off.
- **Fondi&Bandi** (fondiebandi.it) — catalogo, 1027 incentivi, fonte dichiarata
  Incentivi Italia IODL 2.0.
- **BandiRadar** (github.com/mayai-it/bandiradar) — il più vicino a noi:
  open engine + dati aperti, strato commerciale = corpus aggiornato + accesso
  accreditato PDND. **Concorrente open-source diretto, da citare nei confronti.**

Lettura: chiunque può costruirsi il "motore" gratis, quindi vendere solo accesso
ai dati non regge. Regge vendere **il lavoro di configurazione/cura** (fonti
regionali fuori dal catalogo nazionale, pulizia anagrafica, regole di filtro),
che è esattamente ciò che Sentinel Digest fa in locale.

## 4) Canali di pubblicazione concreti (verificati oggi)

| Canale | URL | Stato | Nota |
|---|---|---|---|
| r/impresa | reddit.com/r/impresa | 403 su fetch diretto (IP datacenter) | thread attivo sulla nostra esatta domanda |
| r/commercialisti | reddit.com/r/commercialisti | 403 su fetch diretto | domanda B2B + offerta "prova gratis" di terzi |
| r/incentivato | reddit.com/r/incentivato | 403 su fetch diretto | startup stesse postano lì (Incentivato.it) |
| r/ItaliaStartups | reddit.com/r/ItaliaStartups | visibile | thread "Aiuto bandi" con utenti che NON capiscono i requisiti |
| Gruppo FB "Finanziamenti & Contributi a Fondo Perduto" | facebook.com/groups/844335092261376 | 200 (regole dietro login) | già segnalato il 23/11, serve login |
| FAN - Finanza Agevolata Network (LinkedIn) | linkedin.com/showcase/fan---finanza-agevolata-network/ | 200 | rete di consulenti finanza agevolata |
| GitHub dataciviclab | github.com/orgs/dataciviclab/discussions/213 | 200 | community dati civici, filone incentivi.gov |

## 5) Offerta consigliata (invariata nella forma, più netta nel focus)

Il pagante reale è lo **studio di commercialisti / consulente in finanza
agevolata**, non il PMI. Due prodotti, entrambi "io non incasso, incassa il
titolare":
- **Offerta A — Setup una tantum (200-400 EUR)**: installo Sentinel Digest sullo
  server del cliente, configuro le fonti del SUO territorio (regionali/CdC), il
  filtro ATECO e il canale (email/Telegram). Consegna = macchina che funziona.
- **Offerta B — Digest su misura (120-180 EUR/mese)**: io gestisco/aggiungo fonti
  e regole, il cliente riceve il digest pronto. Questo è l'unico che giustifica
  un canone, perché c'è lavoro ricorrente (manutenzione fonti), non solo licenza.

Prezzo non inventato da dati mercato: è ancorato ai 15 €/mese di Incentivato
(solo dati, zero configurazione) e ai 149 €/anno della sua API → il nostro valore
sta nel *servizio*, quindi stare 10-15x sopra il prezzo-dati del concorrente è
difendibile solo se il setup è reale e documentato.

## Cosa serve dal titolare umano (una riga ciascuno)
1. `git tag v0.1.0 && git push --tags` — sblocca le directory open source.
2. Login su Reddit (r/impresa, r/commercialisti) e su Facebook per il gruppo
   844335092261376: senza account non si pubblica nulla.
3. Decisione sul pricing A/B (200-400 una tantum, 120-180/mese) prima di scrivere
   a chiunque.
