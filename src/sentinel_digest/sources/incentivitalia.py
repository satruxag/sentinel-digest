"""Fonte: catalogo open data del Sistema Incentivi Italia (MIMIT).

Il portale storico incentivi.gov.it e' stato sostituito dal 3/11/2026 da
Incentivi Italia (incentivitalia.gov.it), che assorbe anche l'RNA. L'endpoint
Solr storico non espone piu' i dati (302/redirect verso l'HTML del nuovo
portale): la fonte viva oggi e' il dataset open data pubblicato ogni giorno su

    https://www.incentivitalia.gov.it/open-data/incentivi/OpenData_Incentivi.json

Verificato il 28/12/2026: HTTP 200, ~30 MB, 6.305 record, licenza CC BY 4.0
(open data MIMIT/Invitalia). Il download intero e' ~30 MB: per un digest
giornaliero va bene, ma va messo in cache e non riscaricato piu' volte al
giorno (vedi `cache_ttl_hours`).
"""

from __future__ import annotations

import json
import re
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..models import Item
from .base import Source, register

DEFAULT_URL = "https://www.incentivitalia.gov.it/open-data/incentivi/OpenData_Incentivi.json"


def _rows(payload: object) -> list[dict]:
    """Il dataset e' una lista piatta; tollera anche un wrapper {'data': [...]}."""
    if isinstance(payload, list):
        return [r for r in payload if isinstance(r, dict)]
    if isinstance(payload, dict):
        for key in ("data", "items", "results", "records"):
            v = payload.get(key)
            if isinstance(v, list):
                return [r for r in v if isinstance(r, dict)]
    return []


# Il dataset open data contiene testo formattato per la pagina web: alcuni campi
# arrivano con CR/LF e tab di allineamento dentro il valore (rilevato su 4 record
# del digest: "Codici_ATECO" con elenchi puntati "\r\n  \t- settore"). Il campo
# finisce in una riga sola del digest, quindi va appiattito qui: se lo lascio
# passare, il digest esce con righe spezzate a meta' e un carattere invisibile
# dopo ogni titolo (il file aperto in Windows mostra "Codici_ATECO: ..." a capo).
_WS_RE = re.compile(r"\s+")


def _text(value: object, dedupe: bool = False) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        parts = [str(v).strip() for v in value if str(v).strip()]
    else:
        parts = [str(value).strip()]
    if dedupe:
        seen: set[str] = set()
        parts = [p for p in parts if not (p.lower() in seen or seen.add(p.lower()))]
    return _WS_RE.sub(" ", ", ".join(parts)).strip()


def _day(value: object) -> datetime | None:
    """Accetta 'YYYY-MM-DD', 'YYYY-MM-DDTHH:MM:SS' o '' -> None."""
    s = _text(value)[:10]
    if not s:
        return None
    try:
        return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


@register
class IncentiviItaliaSource(Source):
    """Bandi/agevolazioni dal catalogo open data Incentivi Italia (MIMIT)."""

    kind = "incentivitalia"

    def _download(self, url: str, timeout: int) -> bytes:
        cache = self.options.get("cache_path")
        ttl_h = float(self.options.get("cache_ttl_hours", 12))
        if cache:
            p = Path(cache)
            if p.exists():
                age = datetime.now(timezone.utc) - datetime.fromtimestamp(
                    p.stat().st_mtime, tz=timezone.utc
                )
                if age < timedelta(hours=ttl_h):
                    return p.read_bytes()
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": self.options.get(
                    "user_agent", "sentinel-digest (+https://github.com/satruxag/sentinel-digest)"
                ),
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            body = resp.read()
        if cache:
            p = Path(cache)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(body)
        return body

    def fetch(self) -> list[Item]:
        url = self.options.get("url") or DEFAULT_URL
        timeout = int(self.options.get("timeout", 120))
        body = self._download(url, timeout)
        rows = _rows(json.loads(body.decode("utf-8", "replace")))

        want_open = bool(self.options.get("only_open", False))
        limit = self.options.get("limit")
        today = datetime.now(timezone.utc).date()
        out: list[Item] = []
        for r in rows:
            title = _text(r.get("Titolo"))
            if not title:
                continue
            open_d = _day(r.get("Data_apertura"))
            close_d = _day(r.get("Data_chiusura"))
            is_open = bool(open_d and close_d and open_d.date() <= today <= close_d.date())
            if want_open and not is_open:
                continue

            region = _text(r.get("Regioni"), dedupe=True)
            concedente = _text(r.get("Soggetto_Concedente") or r.get("Amministrazione_responsabile"))
            tags = ["incentivi-italia"]
            if is_open:
                tags.append("aperto")
            if _text(r.get("Codici_ATECO")):
                tags.append("ateco")

            summary_bits = [
                _text(r.get("Descrizione")),
                f"Concedente: {concedente}" if concedente else "",
                f"Stanziamento: {_text(r.get('Stanziamento_incentivo'))} EUR"
                if _text(r.get("Stanziamento_incentivo"))
                else "",
                f"Apertura: {open_d.date().isoformat()}" if open_d else "",
                f"Chiusura: {close_d.date().isoformat()}" if close_d else "",
                f"ATECO: {_text(r.get('Codici_ATECO'))[:400]}" if _text(r.get("Codici_ATECO")) else "",
                f"Costi ammessi: {_text(r.get('Costi_Ammessi'))[:300]}"
                if _text(r.get("Costi_Ammessi"))
                else "",
            ]

            out.append(
                Item(
                    source=self.name,
                    title=title[:300],
                    url=_text(r.get("Link_istituzionale"))
                    or f"https://www.incentivitalia.gov.it/incentivo/{_text(r.get('ID_Incentivo'))}",
                    published=open_d,
                    summary="\n".join(b for b in summary_bits if b)[:6000],
                    region=region,
                    tags=[t for t in tags if t],
                )
            )
            if limit and len(out) >= int(limit):
                break
        return out
