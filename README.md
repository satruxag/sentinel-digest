# Sentinel Digest

**Digest self-hosted di bandi e avvisi pubblici.** Raccoglie da fonti pubbliche, filtra con le tue parole chiave, e ti manda solo quello che ti riguarda. Zero servizi esterni, zero dati che escono dalla tua macchina.

```
sentinel-digest -c config/config.yaml run
profilo=bandi-pmi scaricati=30 filtrati=1 nuovi=0 notificati=0 errori=0
```

(Output di una run vera sulle fonti di esempio, 01/01/2027. **Il conteggio
`scaricati=` cambia ogni giorno**: i tre feed di esempio pubblicano una finestra
mobile di notizie — misurati 72 item il 13/11/2026, 54 il 31/12, 30 l'01/01/2027,
con `limit: 50` per fonte. Misurato oggi, fonte per fonte:
Unioncamere 10, ANSA 8, Il Sole 24 Ore 12. Nessuno di questi numeri e' un
problema: la finestra dei feed si allunga e si accorcia da sola.

`filtrati` oscilla per lo stesso motivo: è il numero di titoli che passano le
keyword, quindi può passare da 0 a 2-3 senza che tu cambi niente — vedi
[La trappola numero uno](#la-trappola-numero-uno-fonti-vive-filtro-che-non-pesca).
Per una run che notifica qualcosa aggiungi le fonti della sezione
[Fonti che pubblicano bandi](#fonti-che-pubblicano-bandi-non-solo-notizie).)

---

## Perché

Chi cerca bandi, contributi e gare perde tempo a controllare a mano decine di siti.
I servizi commerciali partono da 30-80 €/mese e ti mandano tutto, indistinto.

Sentinel Digest gira **sulla tua macchina**, filtra con le tue regole, e costa zero.

## Caratteristiche

- **Self-hosted**: nessun SaaS, nessun account, nessun tracciamento. La config e i dati restano tuoi.
- **Zero dipendenze obbligatorie**: solo libreria standard Python. `PyYAML` è opzionale (leggi la config in JSON senza nemmeno quello).
- **Deduplica**: ogni avviso ha un UID stabile — non ti arriva due volte.
- **Multi-canale**: email (SMTP SSL/STARTTLS), Telegram, Slack, Discord, webhook generico, o solo file su disco.
- **Filtro serio**: includi/escludi, frasi intere con match sul confine di parola, pesi per far emergere ciò che conta, soglia minima di punteggio, età massima degli avvisi.
- **Fonti dichiarative**: RSS/Atom, o HTML di qualunque pagina indice (con selettore regex per le liste strutturate).

## Installazione

### Docker (consigliata)

```bash
git clone https://github.com/satruxag/sentinel-digest.git
cd sentinel-digest

mkdir -p config                    # il clone non include config/ (non è nel repo)
cp examples/config.example.yaml config/config.yaml
$EDITOR config/config.yaml          # metti le tue keyword

docker compose up -d
docker compose logs -f
```

Il container esegue la run ogni 24 ore. I digest finiscono in `./out/`.

> **Non alternare CLI sul host e container sulla stessa `data/`.** Il database
> SQLite appartiene all'utente che l'ha creato: la CLI locale scrive
> `data/bandi-pmi.db` con il *tuo* utente, il container gira come UID 10001, e
> la run dentro il container muore con
> `sqlite3.OperationalError: attempt to write a readonly database`
> (riprodotto il 20/11/2026). Non serve root per rimediare: esegui la pulizia
> *come il container*, che e' l'unico ad avere i permessi sul file
>
> ```bash
> docker run --rm -v "$PWD/data:/app/data" --entrypoint /bin/sh \
>   sentinel-digest:latest -c 'rm -f /app/data/bandi-pmi.db*'
> ```
>
> (verificato il 20/11/2026: dopo la rimozione la run dentro il container torna
> a girare con `... errori=0`; lì il valore era `scaricati=72`, oggi sarebbe un
> altro — vedi la nota sull'output in cima al README). Se invece vuoi usare solo Docker, non toccare
> `data/` dal host: con il volume scritto dal solo container le run ripetute
> funzionano.

### Senza Docker

```bash
git clone https://github.com/satruxag/sentinel-digest.git
cd sentinel-digest
python3 -m venv .venv && . .venv/bin/activate
pip install ".[yaml]"

mkdir -p config                       # il clone NON include config/ (non è nel repo)
cp examples/config.example.yaml config/config.yaml
$EDITOR config/config.yaml            # metti le tue keyword

sentinel-digest -c config/config.yaml doctor   # diagnostica + prova reale del filtro
sentinel-digest -c config/config.yaml test     # verifica le fonti
sentinel-digest -c config/config.yaml run      # esegui
```

> **`doctor`/`test`/`run` senza `config/config.yaml` escono subito con
> `errore: config non trovata`** (riprodotto il 04/12/2026): il file di
> configurazione non è nel repo, va creato dall'esempio come sopra. L'errore
> stampa da sé i due comandi da eseguire.

### Cron (una volta al giorno, 07:00)

```cron
0 7 * * * cd /opt/sentinel-digest && .venv/bin/sentinel-digest -c config/config.yaml run >> var/run.log 2>&1
```

## Comandi

| Comando | Cosa fa |
|---|---|
| `doctor` | Diagnostica: permessi, fonti valide, notifier configurati, **e conta quanti item del momento passano davvero il filtro** |
| `test` | Interroga ogni fonte e mostra i primi item — **usalo prima di ogni run** |
| `run` | Raccoglie, filtra, deduplica, notifica |
| `run --dry-run` | Stampa il digest senza inviare né salvare stato |
| `run --all` | Include anche item già notificati |
| `stats` | Statistiche e coda dei non notificati |
| `export out.json` | Esporta lo storico in JSON |

## Configurazione

Tutto in un file YAML (o JSON). Le credenziali **non** stanno nel file:

```yaml
notify:
  - kind: smtp
    host: smtps.example.it
    port: 465
    tls: ssl
    user: "digest@example.it"
    password: "${SENTINEL_SMTP_PASSWORD}"   # dall'ambiente
    to: ["cliente@example.it"]
```

```bash
export SENTINEL_SMTP_PASSWORD='...'
```

Il campo `tls` accetta solo questi valori, e ne basta uno per scegliere il
comportamento giusto — non serve indovinare la combinazione porta/TLS:

- `ssl` — TLS implicito (di norma porta **465**, il caso di Aruba/Gmail).
- `starttls` — TLS negoziato (di norma porta **587**).
- `none` (o `plain`) — **niente cifratura**: server SMTP locale, MailHog,
  relay in rete fidata. È il caso in cui *non* si vuole STARTTLS.
- `auto` — sceglie `ssl` sulla 465, `starttls` altrimenti. È il default se
  ometti `tls`.

Un valore diverso da questi non viene ignorato in silenzio: la run stampa
`campo 'tls' non riconosciuto: '...' (valori validi: ...)` e `doctor` esce con
`[FAIL] notifier smtp`, cosi' l'errore si vede prima del primo invio e non
dopo.

### Filtro

```yaml
filter:
  include_logic: any        # "any" = basta una, "all" = tutte
  include:
    - "bando"
    - "avviso pubblico"     # frase intera
    - "re:contribut[oi]"    # regex esplicita
  exclude:
    - "graduatoria"
  weights:
    "contributo": 2.0       # alza il punteggio, ordina prima
  max_age_days: 45
  min_score: 1
```

### Aggiungere una fonte

```yaml
sources:
  - name: "Portale gare"
    kind: rss
    url: "https://example.it/feed.xml"
```

Per le PA che non hanno RSS, usa la pagina indice:

```yaml
  - name: "Comune - Bandi"
    kind: html
    url: "https://www.comune.example.it/bandi"
    base_url: "https://www.comune.example.it"
    item_pattern: '<a[^>]+href="(?P<url>(?!mailto:|javascript:|#)[^"]+)"[^>]*>(?P<title>[^<]{15,200})</a>'
```

Il gruppo `(?P<url>...)` e' obbligatorio, `(?P<title>...)` opzionale. Il filtro
`(?!mailto:|javascript:|#)` serve: senza, su una pagina indice reale il pattern
acchiappa anche le email dell'ufficio (`mailto:`) e le ancore interne, e ti
ritrovi un indirizzo di posta notificato come se fosse un bando.

**Verifica sempre** con `sentinel-digest test` prima di affidarti a una fonte: un endpoint morto viene saltato senza rompere la run, ma meglio saperlo.

### La trappola numero uno: fonti vive, filtro che non pesca

I feed di notizie generaliste (`ANSA Economia`, `Il Sole 24 Ore`) sono ottimi
per provare l'installazione, ma non pubblicano bandi: con le keyword di esempio
pescano **0 o 1 item su ~30-72** (misurato il 13/11/2026 e di nuovo l'01/01/2027),
e il conteggio dipende dai titoli del giorno — puo' passare da 0 a 2-3 senza che
tu cambi niente.
In quel caso la run non da' errore: risponde `filtrati=0` e non notifica niente,
che per chi ha appena installato e' indistinguibile da "il prodotto non funziona".

Per questo `doctor` ora scarica gli item reali e conta quanti passano il filtro:

```
prova reale: 30 item scaricati adesso, 1 passano il filtro
  include=9 exclude=3 min_score=1 max_age_days=45
```

Lo stesso comando con una finestra piu' magra puo' chiudere cosi' (misurato il
13/11/2026, quando i feed servivano 72 item):

```
[FAIL] il filtro non pesca nessuno dei 72 item scaricati adesso: con questa
       config la run notificherebbe zero. Rilassa le keyword di include
       (o abbassa min_score).
```

Il caso grave — zero item pescati — `doctor` lo blocca prima che sia `run`
a farlo. Un filtro che pesca poco (1-3 item su cento) invece **non** viene
segnalato: `doctor` risponde `TUTTO OK`. Guarda la riga `prova reale:` e
giudica tu se il numero ti basta.
Per un digest di bandi vero, aggiungi fonti che pubblicano bandi
(vedi sotto) invece di allargare le keyword a caso.

## Fonti verificate

Gli endpoint in `examples/config.example.yaml` sono testati e funzionanti
(ultima verifica: **01/01/2027**, con `sentinel-digest test` — i tre feed
rispondono e sono stati ricontrollati uno per uno):

- **Unioncamere** — `https://www.unioncamere.gov.it/rss` — 10 item
- **ANSA Economia** — `https://www.ansa.it/sito/notizie/economia/economia_rss.xml` — 8 item
- **Il Sole 24 Ore** — `https://www.ilsole24ore.com/rss/italia.xml` — 12 item

Il numero di item dipende dalla finestra del feed in quel momento: lo stesso
`sentinel-digest test` che oggi riporta 10/8/12 ne riportava 72 in totale il
13/11/2026. Che la fonte risponda e che il parser la legga è la cosa stabile;
quanti item contiene, no.

### Fonti che pubblicano bandi (non solo notizie)

**La fonte migliore oggi è il catalogo open data del MIMIT** — non un feed RSS.
Dal 3/11/2026 il portale `incentivi.gov.it` è stato sostituito da **Incentivi
Italia** (`incentivitalia.gov.it`), che pubblica l'intero catalogo come open
data (licenza **CC BY 4.0**). Il tipo di fonte è già incluso:

```yaml
sources:
  - name: "incentivitalia-open-data"
    kind: incentivitalia
    url: "https://www.incentivitalia.gov.it/open-data/incentivi/OpenData_Incentivi.json"
    cache_path: data/cache/OpenData_Incentivi.json   # ~30 MB: evita di riscaricarlo
    cache_ttl_hours: 12
    only_open: true      # solo bandi aperti in corso
```

Verificato il 28/12/2026: **HTTP 200**, **30,5 MB**, **6.305 record**, **561
incentivi aperti**, **265 in scadenza entro 90 giorni**, 21 regioni coperte.
**Ricontrollato l'01/01/2027** (stesso endpoint, stesso HEAD `200` e stessi
30.772.855 byte): **6.343 record**, **390 incentivi aperti**, **85 in scadenza
entro 90 giorni**, **41 regioni** distinte con dati.

I due conteggi non sono in contraddizione e vale la pena capire perché: il
catalogo è vivo, quindi `record` e `aperti` si muovono. Il calo degli "aperti"
(561 -> 390) è in gran parte di calendario — a cavallo di Capodanno scadono i
bandi con finestra annuale — mentre le "regioni" salgono da 21 a 41 perché il
campo `Regioni` è pieno solo per una parte dei record: contarlo su tutti i record
ne fa emergere più di quanti ne avesse la selezione del 28/12. Per la stessa
ragione **non fidarti del campo `Regioni` come filtro geografico**: nel dataset
238 record non hanno `Data_chiusura` (bandi a sportello, senza scadenza) e 12
hanno una chiusura già passata pur essendo presenti nell'elenco. Una fonte open
data va rigiudicata con i tuoi occhi, non con i numeri di un altro giorno.
Campi utili: `Titolo`, `Descrizione`, `Data_apertura`, `Data_chiusura`,
`Regioni`, `Codici_ATECO`, `Soggetto_Concedente`, `Stanziamento_incentivo`,
`Costi_Ammessi`, `Link_istituzionale`, `Gazzetta_ufficiale`.

Una run reale su questa fonte (profilo keyword `bandi-italia`):

```
profilo=bandi-italia scaricati=561 filtrati=396 nuovi=18 notificati=18 errori=0
```

Config pronta: `examples/config.incentivitalia.example.yaml`.
Se pubblichi i dati derivati, **cita la fonte**: "Ministero delle Imprese e del
Made in Italy — Sistema Incentivi Italia", licenza CC BY 4.0.


I tre feed sopra servono a verificare che l'installazione funzioni: sono
notizie generaliste, non bandi. Per un digest utile aggiungi portali che
pubblicano avvisi. Questi rispondono e hanno item correnti che parlano di
bandi (verificati il 13/11/2026, conteggio della parola "bando" nei *titoli*
degli item del momento):

- **Fondazione Cariplo** — `https://www.fondazionecariplo.it/feed` — **ATTENZIONE,
  la schermata Cloudflare e' intermittente**: il 13/11/2026 rispondeva **403** con la
  pagina di challenge ("Just a moment..."), anche con lo User-Agent della CLI; il
  31/12/2026 l'avevo data per scartata, ma il **01/01/2027 la stessa fonte ha
  risposto 10 item, 3 con "bando"**. Se il tuo IP e' in penalita' o il sito alza
  il livello di challenge, ricompare il 403: non dipende dalla config. La fonte
  viene scartata senza rompere la run, ma **non contare su di lei** e non
  dedurne che la lista qui sotto e' stabile.
- **Fondazione con il Sud** — `https://www.fondazioneconilsud.it/rss/` — 10 item, 2 titoli con "bando" (ricontrollato l'01/01/2027: 10 item, 2 con "bando")
- **Federculture** — `https://www.federculture.it/feed` — 10 item, 2 titoli con "bando" (bollettino bandi). Ricontrollato l'01/01/2027: 10 item ma **0 titoli con "bando"** — la finestra del feed scivola, e il conteggio del 13/11 era un'istantanea, non una proprietà della fonte
- **Fondazione CRC** — `https://www.fondazionecrc.it/feed` — 12 item, 0 titoli con "bando": pubblica ricerca e fondi europei, non bandi

Verificati uno per uno il 13/11/2026 e ricontrollati l'01/01/2027. Contano solo
quelli che mettono il bando nel titolo, e quel conteggio e' una fotografia del
giorno: di questa lista **Fondazione con il Sud** e' l'unica che ha confermato
bando nei titoli anche al secondo controllo; Federculture e CRC oggi ne
mostrano 0. Aggiungi una fonte per la sua natura (bollettino di bandi,
indice di avvisi), non per il numero di "bando" contati un giorno.

Metti in conto che le date di un open data pubblico **non sono affidabili come
sembrano**: nel catalogo MIMIT, dei 6.343 record, 39 non hanno `Data_apertura` e
238 non hanno `Data_chiusura` (sono bandi a sportello, aperti fino a
esaurimento fondi — non è un errore del file), e 27 hanno un'apertura **nel
futuro**, quindi non sono ancora bandi aperti. Filtrare con `only_open: true` li
esclude tutti e va bene, ma se ti servono anche i bandi a sportello lo vedi
subito dai campi mancanti invece di aspettarti una notifica che non arriverà.

Verifica i titoli con `sentinel-digest test` prima di aggiungerli: molti
portali PA espongono `/rss` che risponde **HTTP 200 con una pagina HTML**,
non un feed — il parser li scarta e la fonte risulta vuota.

Attenzione: gli endpoint pubblici cambiano senza avviso. Il feed AGID
(`https://www.agid.gov.it/it/rss.xml`) risponde ancora **HTTP 200 ma con una pagina HTML
di manutenzione**, non con l'RSS: un caso da manuale di fonte che sembra viva e non lo è.
Molti portali istituzionali hanno cambiato struttura e i vecchi feed `/rss` o `?format=feed`
rispondono **404**: vanno verificati caso per caso.

## API Python

```python
from sentinel_digest.engine import load_config, run

res = run(load_config("config/config.yaml"))
print(res.summary())      # profilo=... scaricati=... filtrati=... nuovi=...
print(res.errors)         # cosa è andato storto, senza eccezioni
```

## Test

```bash
pip install ".[dev]"      # pytest + ruff
pytest -q
```

`.[dev]` installa solo gli strumenti di test/lint: **non** include `PyYAML`,
quindi la CLI resta senza supporto YAML. Per usare la CLI dopo i test:

```bash
pip install ".[dev,yaml]"   # oppure ".[yaml]"
```

Senza PyYAML la config puo' essere solo JSON: se punti a un `.yaml`, la CLI lo
dice esplicitamente (`la config ... sembra YAML, ma PyYAML non e' installato`)
e ti indica il rimedio, invece di fallire con un traceback JSON.

## Licenza

MIT — vedi [LICENSE](LICENSE).