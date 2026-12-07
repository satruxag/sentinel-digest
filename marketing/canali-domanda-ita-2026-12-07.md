# Canali e domanda — settimana 2026-12-07

Novità reali di questa settimana (tutto verificato con fetch diretto sulle pagine
dei concorrenti, non da riassunti):

1. **Il mercato "strumento per consulenti" è più grande e più caro di quanto
   stimato finora.** Verificati listini pubblici reali (NON il "30-80 €/mese"
   generico del README): Agevolando ProfilaPro **697 €/anno**, Grantzy **150 €/mese**,
   Bandiora **149 €/mese** (119 annuale), Finanzia **gratis per commercialisti**,
   s-Dev FinConsulting gestionale. Il posizionamento "self-hosted, setup una
   tantum" ha ora un tetto di prezzo reale a cui ancorarsi.
2. **Nuovo competitor entrato 2 settimane fa**: Helios (r/usehelios, creato
   1 dic 2026) — agenti AI per appalti e contributi, gestisce la community su
   Reddit. È il formato "agenti AI + community" che compete sul presidio del canale.
3. **Nuovo canale directory tecnico aperto**: `selfhosttools.com` ha categoria
   "Small Business" (63 tool) e "Finance" (6) con pulsante "Submit a tool" —
   submission in 48h, **nessun account richiesto** ("No account needed").
   È un canale dove Sentinel Digest (MIT, self-hosted) è in target per categoria.

## 1) Listini reali dei concorrenti (fonti primarie, verificate 07/12/2026)

| Strumento | Prezzo pubblico verificato | Fonte (pagina prezzi diretta) |
|---|---|---|
| Agevolando ProfilaPro | **697 €/anno + IVA** (3 anagrafiche incluse; +10 €/anagrafica/anno) | https://www.agevolando.eu/prezzi-e-licenze/ e https://www.agevolando.eu/profilapro/ |
| Agevolando Essential | 119 €/anno (1 provincia) | stessa pagina |
| Agevolando Standard | 297 €/anno (tutta Italia) | stessa pagina |
| Grantzy (studi/consulenti) | **150 €/mese + IVA** (1 persona inclusa; +45 €/persona/mese) | https://grantzy.com/ |
| Bandiora Piano Consulente | **149 €/mese** (119 €/mese se annuale), fino a 10 clienti | https://bandiora.it/professionisti |
| Finanzia (commercialisti) | **gratis** per commercialisti/consulenti; Piano Impresa 20 €/mese | https://finanzia.cloud/blog/funzioni-crm-finanza-agevolata |
| s-Dev FinConsulting | 300 € setup una tantum + 300 €/anno base (moduli a blocchi) | https://s-dev.it/finconsulting |

Lettura: il segmento consulenti/commercialisti paga **1.500–1.800 €/anno** di
listino. Finanzia aggredisce con "gratis per i commercialisti" (modello
freemium → upsell pratiche). s-Dev è l'unico con **setup una tantum + canone**,
il modello più vicino a quello che possiamo offrire.

## 2) Competitor nuovo (presidio canale): Helios

- Sub creato 1 dic 2026: https://www.reddit.com/r/usehelios/
- Posizionamento: "team di agenti AI — ricerca opportunità, analisi requisiti,
  preparazione offerte e domande". Account u/usehelios gestisce la community e
  risponde nei thread di r/impresa (es. su Autoimpiego centro-nord).
- Implicazione: il formato "agenti AI + community proprietaria" è già in campo
  e occupa il canale Reddit. Non conviene competere sul presidio community;
  conviene il posizionamento opposto: **tool neutro, self-hosted, dati in casa**.

## 3) Canale concreto dove pubblicare (senza account)

- **selfhosttools.com** — "Submit a tool", form: https://selfhosttools-suggest.paperform.co/
  Categorie pertinenti: Small Business (63), Finance (6), Privacy (74).
  Requisiti tipici delle directory: open source, deploy Docker, mantenuto,
  adozione minima. Sentinel Digest: MIT, Docker, attivo → in target.
  **Richiede solo il form, nessun account/registrazione.**
- **italiaopensource.com** — directory italiana open source, filtro licenza MIT
  disponibile, 126 item. Ha una pipeline di submission (verificare se richiede
  account GitHub per la PR).
- Altri aggregatori self-hosted trovati: openreplace.com/self-hosted,
  selfhosthub.dev (Submit a project), awesome-selfhost-docker.vercel.app (PR su GitHub).

## 4) Offerta "senza incassare direttamente" — valutazione

Il modello **setup una tantum + digest/canone** è coerente con s-Dev
(300 € setup + 300 €/anno) e con i listini sopra. Proposta realistica,
ancorata al mercato verificato:

- **Setup e personalizzazione di Sentinel Digest** (installazione sul server del
  cliente, config fonti regionali + parole chiave, test end-to-end di consegna):
  **250–400 € una tantum**.
- **Digest settimanale su misura** (gestione continuativa fonti + anagrafica
  clienti dello studio): **120–200 €/mese**, sotto Agevolando ProfilaPro (697 €/anno
  ≈ 58 €/mese) come prezzo entry, ma con lavoro umano incluso.
- Variante "senza incassare io": il titolare cede il setup a un consulente/sysadmin
  partner che fattura al cliente finale; Sentinel Digest resta MIT e gratuito.

## 5) Cosa NON ho trovato (onesto)

- Nessun thread nuovo con **domanda esplicita di acquisto** questa settimana
  oltre a quelli già riportati (r/impresa 1x54ag5, r/commercialisti 1wn3ov2).
- Nessuna directory che accetti **account-less submission oltre a selfhosttools**.
- incentivi.gov.it resta non raggiungibile da qui (DNS ok, TLS timeout —
  geo-block datacenter). Se il cliente gira su VPS italiana, ok; altrimenti serve relay.

## 6) Cosa serve dal titolare umano (invariato + nuovo)

1. `git tag v0.1.0 && git push --tags` (non fatto dai run precedenti).
2. Account Reddit + Facebook gruppo 844335092261376 per pubblicare (nessun account = nessun post).
3. Decidere pricing A/B (setup 250–400 € una tantum; digest 120–200 €/mese) prima di scrivere a chiunque.
4. **Nuovo**: inviare la submission a selfhosttools.com (form paperform, no account) — si può fare senza registrazione, ma richiede la decisione di pubblicare la descrizione del tool.
