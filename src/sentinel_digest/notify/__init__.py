"""Invio del digest: stdout, file, SMTP, webhook (Telegram/Slack/Discord)."""

from __future__ import annotations

import json
import logging
import os
import re
import smtplib
import socket
import ssl
import urllib.error
import urllib.request
from email.message import EmailMessage

from ..render import render_html, render_text

log = logging.getLogger(__name__)


class Notifier:
    def send(self, profile: str, matches, generated, html: str, text: str) -> bool:
        raise NotImplementedError


class FolderNotifier(Notifier):
    """Scrive il digest su disco: base per debug e per servirlo via web."""

    kind = "folder"

    def __init__(self, cfg: dict):
        from pathlib import Path

        self.dir = Path(cfg.get("path", "out"))
        self.dir.mkdir(parents=True, exist_ok=True)

    def send(self, profile, matches, generated, html, text) -> bool:
        stamp = generated.strftime("%Y%m%d-%H%M")
        (self.dir / f"{profile}-{stamp}.html").write_text(html, encoding="utf-8")
        (self.dir / f"{profile}-{stamp}.txt").write_text(text, encoding="utf-8")
        (self.dir / f"{profile}-latest.html").write_text(html, encoding="utf-8")
        log.info("digest scritto in %s", self.dir)
        return True


class StdoutNotifier(Notifier):
    kind = "stdout"

    def send(self, profile, matches, generated, html, text) -> bool:
        print(text)
        return True


# Valori accettati per il campo `tls`. Cambiarli significa cambiare l'API della
# config: `_TLS_MODES` e' l'unico posto da toccare.
_TLS_MODES = ("auto", "ssl", "starttls", "plain", "none")

# Marcatori di sostituzione non risolta: `expand_env` lascia il testo `${VAR}`
# cosi' com'e' quando la variabile d'ambiente non esiste. Un segnaposto interno
# all'URL (endpoint, non campo a se') non e' distinguibile da un URL sbagliato:
# senza questo controllo finiva in un errore che consigliava di cambiare un URL
# che era giusto (verificato su clone pulito: `ha risposto HTTP 404: controlla
# l'URL del webhook e il token` con `bot${SENTINEL_TG_TOKEN}` nell'URL).
def _placeholder(v) -> str | None:
    """Ritorna il nome della variabile d'ambiente non risolta, se c'e'.

    Solo per il valore INTERO `${VAR}` ("questa credenziale non e' impostata");
    un `${VAR}` dentro un testo piu' lungo non e' una credenziale assente ma un
    pezzo di URL/password e va cercato nel posto in cui si usa.

    La variabile deve essere ASSENTE dall'ambiente: `load_config` espande gia'
    `${VAR}` leggendo `os.environ`, quindi un `${VAR}` che arriva fin qui e' la
    prova che la variabile non esiste, e un notifier costruito a mano (test, API
    Python) con la variabile invece impostata non deve essere rifiutato. Senza
    questo controllo si sarebbe bloccata un'installazione corretta dicendo
    "esportala" a una variabile gia' esportata (misurato sul caso di test).
    """
    if not isinstance(v, str):
        return None
    m = re.fullmatch(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", v.strip())
    if not m:
        return None
    return m.group(1) if m.group(1) not in os.environ else None


class CredenzialeMancante(ValueError):
    """Un campo della config punta a `${VAR}` e quella variabile non e' impostata.

    Prima questo caso non si vedeva: la run non trovava `user:` vuoto e tentava
    comunque una connessione senza autenticazione, che finiva in un timeout di
    30 secondi ("tempo scaduto nel contatto della destinazione") e su una porta
    non raggiungibile ne faceva perdere 30 anche col credential corretto
    (misurato il 25/12/2026 su un clone pulito, con l'esempio del README).
    """


class SmtpNotifier(Notifier):
    """SMTP con TLS implicito (465), STARTTLS (587), o senza cifratura.

    `tls` vale `auto` (default: SSL su 465, STARTTLS altrove), `ssl`/`tls`/
    `implicit`, `starttls`, oppure `plain`/`none` per un server che non offre
    cifratura. Un valore non riconosciuto e' un errore subito, non un fallback
    silenzioso su STARTTLS: prima `tls: plain` veniva ignorato e la connessione
    cadeva comunque su STARTTLS, che su un server senza quella extension
    rispondeva `STARTTLS extension not supported by server` senza mai nominare
    il campo scritto male.
    """

    kind = "smtp"

    def __init__(self, cfg: dict):
        self.host = cfg["host"]
        self.port = int(cfg.get("port", 465))
        self.user = cfg.get("user") or cfg.get("username")
        self.password = cfg.get("password") or ""
        self.sender = cfg.get("from") or self.user
        self.to = cfg["to"] if isinstance(cfg["to"], list) else [cfg["to"]]
        # `${SENTINEL_SMTP_PASSWORD}` non impostata restava la stringa letterale:
        # o si inviava quella come password (e il server rispondeva "credenziali
        # rifiutate", parole che non esistono da nessuna parte nella config) o,
        # con `user` vuoto, si tentava l'invio in chiaro senza autenticazione
        # fino al timeout. Qui si dice subito quale variabile manca.
        for campo in ("user", "password"):
            var = _placeholder(cfg.get(campo))
            if var:
                raise CredenzialeMancante(
                    f"campo '{campo}' di questa voce smtp vale ${{{var}}}, ma la variabile "
                    f"d'ambiente {var} non e' impostata: la run invierebbe la stringa "
                    f"'${{{var}}}' come valore, oppure (se anche 'user' e' vuoto) tenterebbe "
                    "l'invio senza autenticazione. Esportala:\n"
                    f"    export {var}='...'"
                )
        # `tls` puo' arrivare da YAML scritto a mano: normalizza case e spazi
        # (" SSL " -> ssl). Un valore vuoto o assente resta "auto".
        grezzo = str(cfg.get("tls") or "auto").strip().lower()
        if grezzo in ("implicit",):
            grezzo = "ssl"
        if grezzo == "auto":
            grezzo = "ssl" if self.port == 465 else "starttls"
        if grezzo not in _TLS_MODES:
            raise ValueError(
                f"campo 'tls' non riconosciuto: {cfg.get('tls')!r} in questa voce notify "
                f"(valori validi: {', '.join(_TLS_MODES)}; 'none' o 'plain' = server "
                "senza cifratura, 'ssl' = porta 465, 'starttls' = porta 587)"
            )
        self.mode = grezzo
        self.timeout = int(cfg.get("timeout", 30))

    def send(self, profile, matches, generated, html, text) -> bool:
        msg = EmailMessage()
        msg["Subject"] = f"[{profile}] {len(matches)} segnalazioni - {generated.strftime('%d/%m/%Y')}"
        msg["From"] = self.sender
        msg["To"] = ", ".join(self.to)
        msg.set_content(text)
        msg.add_alternative(html, subtype="html")

        ctx = ssl.create_default_context()
        if self.mode == "ssl":
            with smtplib.SMTP_SSL(self.host, self.port, timeout=self.timeout, context=ctx) as s:
                if self.user:
                    s.login(self.user, self.password)
                s.send_message(msg)
        elif self.mode == "starttls":
            with smtplib.SMTP(self.host, self.port, timeout=self.timeout) as s:
                s.ehlo()
                s.starttls(context=ctx)
                s.ehlo()
                if self.user:
                    s.login(self.user, self.password)
                s.send_message(msg)
        else:
            # `none`/`plain`: server che non espone cifratura (relay interno,
            # smarthost locale). Qui NON si chiama starttls, altrimenti la
            # scelta dell'utente non avrebbe effetto.
            with smtplib.SMTP(self.host, self.port, timeout=self.timeout) as s:
                if self.user:
                    s.login(self.user, self.password)
                s.send_message(msg)
        log.info("digest inviato via SMTP a %s", ", ".join(self.to))
        return True


class WebhookNotifier(Notifier):
    """Telegram (sendMessage), Slack, Discord o webhook generico."""

    kind = "webhook"

    def __init__(self, cfg: dict):
        self.url = cfg["url"]
        self.format = (cfg.get("format") or "telegram").lower()
        self.chat_id = cfg.get("chat_id")
        self.max_len = int(cfg.get("max_len", 3900))
        self.user_agent = cfg.get("user_agent", "SentinelDigest/0.1")
        # `${VAR}` dentro l'URL: espansione non avvenuta -> si sta per chiamare
        # un endpoint sbagliato. Un endpoint inesistente fa rispondere 404, e
        # l'errore generico diceva "controlla l'URL del webhook e il token": un
        # consiglio alla cieca su un URL che era corretto (verificato il
        # 25/12/2026). Qui si nomina la variabile da impostare.
        mancanti = [
            v for v in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", self.url)
            if v not in os.environ
        ]
        if mancanti:
            raise CredenzialeMancante(
                f"l'URL di questa voce webhook contiene ${{{mancanti[0]}}}, ma la variabile "
                f"d'ambiente {mancanti[0]} non e' impostata: l'invio finirebbe su un "
                "endpoint inesistente. Esportala:\n"
                f"    export {mancanti[0]}='...'"
            )
        var_chat = _placeholder(self.chat_id)
        if var_chat:
            raise CredenzialeMancante(
                f"campo 'chat_id' di questa voce webhook vale ${{{var_chat}}}, ma la "
                f"variabile d'ambiente {var_chat} non e' impostata. Esportala:\n"
                f"    export {var_chat}='...'"
            )

    def _chunks(self, text: str) -> list[str]:
        """Spezza il digest in blocchi che rispettano `max_len`.

        Due vincoli, entrambi misurati su invii reali:

        1. Un URL di bando con parametri di tracciamento (le PA ne usano di
           centinaia di caratteri) e' UNA riga sola, piu' lunga del limite.
           Tagliando solo sui newline quel blocco superava `max_len`
           (misurato: digest da 721 char, `max_len=100` -> un chunk da 446)
           e Telegram rispondeva `message is too long`, facendo fallire la
           notifica. Inoltre il taglio ingenuo emetteva un PRIMO chunk vuoto.

        2. Un digest e' fatto di schede separate da riga vuota (titolo, meta,
           sommario, url, `match:`). Tagliando riga per riga al confine si
           spezzava la scheda a meta': il messaggio successivo iniziava con
           `   match: economia` o con l'URL orfano, senza il titolo a cui
           riferirsi (osservato il 11/12/2026 su un invio reale, 40 schede
           -> 4 messaggi; riprodotto in modo deterministico qui sotto).

        Qui: si accumulano SCHEDE intere finche' entrano; solo una scheda
        singola piu' lunga del limite viene poi spezzata riga per riga (e,
        all'occorrenza, a caratteri), senza mai emettere blocchi vuoti ne'
        superare il limite.
        """
        if self.max_len <= 0:
            return [text]

        out: list[str] = []
        cur = ""
        for block in self._split_blocks(text):
            if len(block) > self.max_len:
                # La scheda da sola non entra: la si spezza riga per riga.
                if cur:
                    out.append(cur)
                    cur = ""
                out.extend(self._split_long_block(block))
                continue
            if len(cur) + len(block) > self.max_len:
                out.append(cur)
                cur = ""
            cur += block
        if cur or not out:
            out.append(cur)
        return out

    @staticmethod
    def _split_blocks(text: str) -> list[str]:
        """Divide il digest in schede su riga vuota, conservando i separatori.

        Ogni scheda include la propria riga vuota finale, cosi' la
        ricomposizione dei chunk e' identica al testo di partenza. Un blocco
        che da solo sfonda il limite resta comunque un blocco unico: lo
        sminuzza il chiamante.
        """
        blocks: list[str] = []
        cur: list[str] = []
        for line in text.splitlines(True):
            if line.strip() == "" and cur:
                cur.append(line)
                blocks.append("".join(cur))
                cur = []
            else:
                cur.append(line)
        if cur:
            blocks.append("".join(cur))
        return blocks

    def _split_long_block(self, block: str) -> list[str]:
        """Spezza una singola scheda troppo lunga: righe intere, poi caratteri."""
        out: list[str] = []
        cur = ""
        for line in block.splitlines(True):
            while len(line) > self.max_len:
                if cur:
                    out.append(cur)
                    cur = ""
                out.append(line[: self.max_len])
                line = line[self.max_len :]
            if len(cur) + len(line) > self.max_len:
                out.append(cur)
                cur = ""
            cur += line
        if cur:
            out.append(cur)
        return out

    def send(self, profile, matches, generated, html, text) -> bool:
        headers = {"Content-Type": "application/json", "User-Agent": self.user_agent}
        for chunk in self._chunks(text):
            if self.format == "slack":
                payload = {"text": chunk}
            elif self.format == "discord":
                payload = {"content": chunk}
            elif self.format == "telegram":
                if not self.chat_id:
                    # `format` non dichiarato -> "telegram": un webhook generico
                    # dichiarato senza format finiva qui con l'errore "manca
                    # chat_id" e nessuna indicazione su cosa fare (verificato il
                    # 01/01/2027 su installazione pulita). Il nome del campo da
                    # aggiungere, o il valore alternativo, vanno detti.
                    raise ValueError(
                        "nota webhook: 'format' non e' dichiarato, quindi vale "
                        "'telegram' (il default), ma il campo 'chat_id' manca. "
                        "Aggiungi chat_id alla voce, oppure dichiara il formato:\n"
                        "    format: generic   # payload {profile,text,items}"
                    )
                payload = {
                    "chat_id": self.chat_id,
                    "text": chunk,
                    "disable_web_page_preview": True,
                }
            else:
                payload = {"profile": profile, "text": chunk, "items": len(matches)}
            req = urllib.request.Request(
                self.url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST"
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status >= 300:
                    raise RuntimeError(f"webhook HTTP {resp.status}")
        log.info("digest inviato via webhook (%s)", self.format)
        return True


NOTIFIERS = {
    "folder": FolderNotifier,
    "stdout": StdoutNotifier,
    "smtp": SmtpNotifier,
    "webhook": WebhookNotifier,
}


# Campi obbligatori per ciascun notifier: servono anche al doctor, per
# accorgersi di una config incompleta prima della run.

def describe_failure(exc: BaseException) -> str:
    """Traduce un errore tecnico in una riga utile per chi legge il log.

    Nella run compaiono messaggi come `notify smtp: 'host'` (un KeyError nudo,
    che non dice ne' cosa manca ne' dove) o `<urlopen error [Errno 111]
    Connection refused>` (interni di urllib). Qui diventano frasi con la
    conseguenza pratica e il campo da correggere.
    """
    name = type(exc).__name__
    if isinstance(exc, KeyError):
        campo = exc.args[0] if exc.args else "?"
        return (
            f"manca il campo obbligatorio {campo!r} in questa voce notify "
            f"(obbligatori: {', '.join(REQUIRED_FIELDS.get('smtp', ())) } per smtp, "
            f"url per webhook)"
        )
    if isinstance(exc, urllib.error.HTTPError):
        return (
            f"la destinazione ha risposto HTTP {exc.code}: "
            "controlla l'URL del webhook e il token"
        )
    if isinstance(exc, urllib.error.URLError):
        return f"destinazione non raggiungibile: {exc.reason} (URL giusto? rete raggiungibile?)"
    if isinstance(exc, smtplib.SMTPAuthenticationError):
        return (
            f"SMTP ha rifiutato credenziali (codice {exc.smtp_code}): "
            "controlla user e la variabile d'ambiente della password"
        )
    # socket.gaierror e' un OSError e arrivava qui nudo ("gaierror: [Errno -2]
    # Name or service not known"): il nome host e' sbagliato o non risolve.
    if isinstance(exc, socket.gaierror):
        return (
            "il nome del server non risolve "
            f"({exc}): controlla l'indirizzo in questa voce notify"
        )
    if isinstance(exc, (TimeoutError, socket.timeout)):
        return "tempo scaduto nel contatto della destinazione (server lento o irraggiungibile)"
    if isinstance(exc, ConnectionError):
        return f"connessione rifiutata o interrotta: {exc} (host e porta giusti?)"
    if isinstance(exc, smtplib.SMTPException):
        return f"errore SMTP: {exc}"
    if isinstance(exc, OSError):
        return f"errore di rete: {exc}"
    if isinstance(exc, CredenzialeMancante):
        return str(exc)
    if isinstance(exc, ValueError):
        return str(exc)
    return f"{name}: {exc}"


REQUIRED_FIELDS = {"smtp": ("host", "to"), "webhook": ("url",)}


def valid_kinds() -> str:
    """Elenco dei kind validi in forma leggibile, per i messaggi all'utente.

    Non usare `sorted(NOTIFIERS)` nei messaggi: stampa la repr della lista
    (['folder', 'smtp', ...]), che per un utente finale e' rumore.
    """
    return ", ".join(sorted(NOTIFIERS))


def check_notifier(cfg: dict) -> str | None:
    """Verifica una voce `notify` senza costruirla. Ritorna None se ok,
    altrimenti il motivo, in italiano e gia' pronto da stampare."""
    kind = cfg.get("kind", "stdout")
    if kind not in NOTIFIERS:
        suggerimento = ""
        vicini = [k for k in NOTIFIERS if k.startswith(str(kind)[:3])]
        if vicini:
            suggerimento = f" - intendevi {vicini[0]!r}?"
        return (
            f"kind sconosciuto {kind!r}{suggerimento} "
            f"(kind validi: {valid_kinds()})"
        )
    mancanti = [k for k in REQUIRED_FIELDS.get(kind, ()) if not cfg.get(k)]
    if mancanti:
        return f"mancano i campi obbligatori: {', '.join(mancanti)}"
    # Credenziali non risolte. Qui si valida senza costruire il notifier: il
    # doctor non deve creare la cartella di `folder` ne' connettersi a un URL.
    if kind == "smtp":
        for campo in ("host", "user", "password"):
            var = _placeholder(cfg.get(campo))
            if var:
                return f"campo '{campo}' vale ${{{var}}} ma la variabile d'ambiente {var} non e' impostata (export {var}='...')"
    if kind == "webhook":
        var = None
        for campo in ("url", "chat_id"):
            valore = cfg.get(campo)
            if campo == "url" and isinstance(valore, str):
                trovate = [
                    v for v in re.findall(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}", valore)
                    if v not in os.environ
                ]
                if trovate:
                    var, campo = trovate[0], "url"
                    break
            var = _placeholder(valore)
            if var:
                break
        if var:
            return f"campo '{campo}' contiene ${{{var}}} ma la variabile d'ambiente {var} non e' impostata (export {var}='...')"
    return None


def build_notifier(cfg: dict) -> Notifier:
    kind = cfg.get("kind", "stdout")
    cls = NOTIFIERS.get(kind)
    if cls is None:
        raise ValueError(f"notifier non valido: {check_notifier(cfg)}")
    return cls(cfg)  # type: ignore[arg-type]


__all__ = [
    "NOTIFIERS",
    "REQUIRED_FIELDS",
    "CredenzialeMancante",
    "FolderNotifier",
    "Notifier",
    "SmtpNotifier",
    "StdoutNotifier",
    "WebhookNotifier",
    "build_notifier",
    "check_notifier",
    "describe_failure",
    "render_html",
    "render_text",
    "valid_kinds",
]
