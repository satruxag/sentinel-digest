"""Copertura per sources/html.py e render.py: nessuna rete, nessuna dipendenza."""

from __future__ import annotations

from datetime import datetime, timezone

T0 = datetime(2026, 10, 23, 6, 0, tzinfo=timezone.utc)

from sentinel_digest.filtering import Match
from sentinel_digest.models import Item
from sentinel_digest.render import render_html, render_text
from sentinel_digest.sources.html import HtmlListSource

HTML_INDEX = """
<html><body>
  <ul class="bandi">
    <li><a href="/bando/123">Bando contributi digitalizzazione PMI 2026</a></li>
    <li><a href="https://altra.pa.it/avviso/9">Avviso pubblico per la formazione dei dipendenti</a></li>
    <li><a href="mailto:ufficio@comune.it">Scrivi all'ufficio bandi del comune</a></li>
    <li><a href="#top">Torna su nella pagina indice dei bandi</a></li>
  </ul>
</body></html>
"""


# --- sources/html.py: modalita' regex ---------------------------------------

def test_html_regex_estrae_url_relativi_e_assoluti():
    src = HtmlListSource(
        "Comune - Bandi",
        {
            "url": "https://www.comune.example.it/bandi",
            "base_url": "https://www.comune.example.it",
            "item_pattern": r'<a[^>]+href="(?P<url>[^"]+)"[^>]*>(?P<title>[^<]{15,200})</a>',
        },
    )
    items = src._from_regex(
        HTML_INDEX,
        r'<a[^>]+href="(?P<url>[^"]+)"[^>]*>(?P<title>[^<]{15,200})</a>',
        "https://www.comune.example.it",
        50,
    )
    urls = [i.url for i in items]
    assert "https://www.comune.example.it/bando/123" in urls, "href relativo va risolto sul base_url"
    assert "https://altra.pa.it/avviso/9" in urls, "href assoluto va lasciato intatto"
    assert items[0].title == "Bando contributi digitalizzazione PMI 2026"
    assert all(i.source == "Comune - Bandi" for i in items)


def test_html_regex_rispetta_limit():
    src = HtmlListSource("X", {"url": "https://x.test/"})
    items = src._from_regex(
        HTML_INDEX, r'<a[^>]+href="(?P<url>[^"]+)"[^>]*>(?P<title>[^<]{15,200})</a>', "https://x.test/", 2
    )
    assert len(items) == 2


# --- sources/html.py: modalita' CSS/link-scan -------------------------------

def test_html_css_salta_mailto_anchor_e_link_corti():
    src = HtmlListSource(
        "Comune", {"url": "https://www.comune.example.it/bandi", "base_url": "https://www.comune.example.it"}
    )
    items = src._from_css(HTML_INDEX, "https://www.comune.example.it", 50)
    urls = [i.url for i in items]
    assert "https://www.comune.example.it/bando/123" in urls
    assert not any(u.startswith("mailto:") for u in urls), "mailto non e' un bando"
    assert not any(u.endswith("#top") for u in urls), "ancora interna non e' un bando"
    # il testo dell'ancora '#top' e' < 12 caratteri di contenuto utile -> escluso
    assert all(len(i.title) > 12 for i in items)


def test_html_css_rispetta_limit():
    src = HtmlListSource("Comune", {"url": "https://x.test/"})
    items = src._from_css(HTML_INDEX, "https://x.test/", 1)
    assert len(items) == 1


# --- render.py --------------------------------------------------------------

def _match(title="Bando per l'innovazione <PMI>", summary="", hits=None, published=True):
    it = Item(
        source="Comune & Co",
        title=title,
        url="https://example.test/bando?a=1&b=2",
        summary=summary,
        region="Lazio",
        published=datetime(2026, 10, 23, tzinfo=timezone.utc) if published else None,
    )
    return Match(item=it, score=2.0, hits=hits or ["bando"])


def test_render_text_intestazione_e_conteggio():
    out = render_text([_match(), _match("Avviso PNRR")], "bandi-pmi", T0)
    assert "DIGEST BANDI-PMI" in out
    assert "2 segnalazioni" in out
    assert "match: bando" in out


def test_render_text_senza_fonti_non_aggiunge_footer():
    out = render_text([_match()], "p", T0)
    assert "Sentinel Digest |" not in out
    out2 = render_text([_match()], "p", T0, base_url="https://x.test")
    assert "Sentinel Digest | https://x.test" in out2


def test_render_text_lista_vuota_e_data_assente():
    out = render_text([_match(published=False)], "p", T0)
    assert "data n.d." in out
    empty = render_text([], "p", T0)
    assert "0 segnalazioni" in empty


def test_render_html_esegue_escape_di_titolo_e_url():
    out = render_html([_match()], "p", T0)
    assert "<PMI>" not in out, "il titolo deve essere escapato"
    assert "&lt;PMI&gt;" in out
    assert "?a=1&amp;b=2" in out, "l'URL deve essere escapato"


def test_render_html_html_struttura_e_stato_vuoto():
    out = render_html([_match()], "bandi-pmi", T0, base_url="https://x.test")
    assert out.startswith("<!doctype html>")
    assert "Digest Bandi-Pmi" in out
    assert "https://x.test" in out
    empty = render_html([], "p", T0)
    assert "Nessuna nuova segnalazione" in empty


# --- controllo dei caratteri di controllo nel digest -------------------------
# Titoli e sommari sono dato non fidato (feed RSS, open data MIMIT): contengono
# CR/LF e tab. Se arrivano cosi' al digest, una "segnalazione" diventa tre righe
# nel file di testo e il titolo nel documento HTML spezza il markup.
# Rilevato su dati reali: 4 record del dataset incentivi con "\r\n\t" dentro
# "Codici_ATECO" finivano in out/bandi-pmi-latest.txt.


def _sporca(**kw) -> Match:
    base = dict(
        source="incentivi-italia",
        title="Bando FESR Liguria",
        url="https://example.test/bando",
        summary="",
    )
    base.update(kw)
    return Match(item=Item(**base), score=2.0, hits=["bando"])


def test_render_text_titolo_con_newline_non_spezza_la_segnalazione():
    out = render_text([_sporca(title="Bando FESR Liguria\nincentivi per PMI")], "p", T0)
    assert "Bando FESR Liguria incentivi per PMI" in out
    assert "Bando FESR Liguria\nincentivi" not in out
    # una segnalazione = una riga di titolo: il conteggio delle righe non mente
    assert len([line for line in out.split("\n") if line.startswith("1. ")]) == 1


def test_render_text_sommario_con_cr_tab_resta_una_riga():
    out = render_text(
        [_sporca(summary="ATECO: settori\r\n  \t- siderurgia;\r\n  \t- carbone;")],
        "p",
        T0,
    )
    assert "\r" not in out and "\t" not in out
    assert "ATECO: settori - siderurgia; - carbone;" in out


def test_render_html_titolo_con_newline_non_inietta_righe():
    out = render_html([_sporca(title="Bando <PMI>\nseconda riga")], "p", T0)
    assert "\nseconda riga" not in out
    assert "&lt;PMI&gt; seconda riga" in out, "escape e appiattimento devono coesistere"


def test_render_html_sommario_con_cr_non_lascia_caratteri_invisibili():
    out = render_html([_sporca(summary="riga1\r\n\triga2")], "p", T0)
    assert "\r" not in out and "\t" not in out
    assert "riga1 riga2" in out


# --- incentivitalia: i campi del dataset vanno appiattiti --------------------


def test_incentivitalia_text_appiattisce_cr_e_tab():
    from sentinel_digest.sources.incentivitalia import _text

    assert _text("a\r\n\tb") == "a b"
    assert _text(["x\r\n", "  y\t"]) == "x, y"
    assert _text(None) == ""


def test_incentivitalia_item_reale_non_ha_caratteri_di_controllo():
    """I campi del dataset reale, letti da _rows, non portano CR/LF/tab."""
    from sentinel_digest.sources.incentivitalia import _rows, _text

    payload = [
        {
            "ID_Incentivo": "1",
            "Titolo": "Macchinari innovativi - Nuovo Bando",
            "Descrizione": "descrizione",
            "Codici_ATECO": "Tutti i settori\r\n  \t- siderurgia;\r\n  \t- carbone;",
            "Link_istituzionale": "https://example.test/i/1",
        }
    ]
    riga = _rows(payload)[0]
    for campo in ("Titolo", "Descrizione", "Codici_ATECO"):
        valore = _text(riga.get(campo))
        assert "\r" not in valore and "\n" not in valore and "\t" not in valore


# --- notify: spezzatura del digest per i canali con limite di lunghezza ------
# Telegram rifiuta i messaggi oltre ~4096 char con "message is too long": se il
# digest non viene spezzato la notifica fallisce in silenzio per l'utente.

from sentinel_digest.notify import WebhookNotifier


def _chunker(max_len):
    return WebhookNotifier(
        {"url": "http://127.0.0.1:1/hook", "format": "telegram", "chat_id": "1", "max_len": max_len}
    )


def test_chunks_riga_lunga_viene_spezzata_e_non_supera_il_limite():
    """Un URL di bando con parametri e' UNA riga piu' lunga del limite."""
    n = _chunker(100)
    url_lungo = "https://pa.example.it/bando?id=" + "A" * 400
    chunks = n._chunks(url_lungo)
    assert all(len(c) <= 100 for c in chunks), f"chunk oltre max_len: {[len(c) for c in chunks]}"
    assert all(chunks), "nessun chunk vuoto da inviare"
    assert "".join(chunks) == url_lungo, "la spezzatura non deve perdere caratteri"


def test_chunks_nessun_blocco_vuoto_in_testa_quando_la_prima_riga_sfonda():
    n = _chunker(100)
    chunks = n._chunks("X" * 250)
    assert chunks[0] != "", "il taglio ingenuo emetteva un primo chunk vuoto"


def test_chunks_spezzatura_reale_del_digest():
    """Caso misurato: digest reale con URL lungo, max_len=100."""
    long_url = "https://www.example-pa.it/bandi/avviso?id=" + "A" * 400
    it = Item(source="Comune", title="Bando " + "x" * 120, url=long_url)
    m = Match(item=it, score=1, hits=["bando"])
    txt = render_text([m], "p", T0)
    chunks = _chunker(100)._chunks(txt)
    assert all(len(c) <= 100 for c in chunks), "un chunk supera il limite -> Telegram rifiuta"
    assert all(chunks), "nessun chunk vuoto"
    assert "".join(chunks) == txt, "il digest riconcatenato deve essere identico"


def test_chunks_testo_corto_resta_una_sola_parte():
    n = _chunker(3900)
    assert n._chunks("riga breve") == ["riga breve"]


def test_chunks_non_spezza_una_scheda_dal_suo_titolo():
    """Difetto del 11/12/2026 (invio reale, 40 schede -> 4 messaggi):

    il taglio riga-per-riga spezzava la scheda a meta'. Il 2' messaggio
    apriva con `   match: economia` orfano: una riga di dettaglio senza il
    titolo del bando a cui si riferisce. Il lettore riceve un frammento che
    non sa collegare a nulla.

    Costruzione deterministica: schede da 5 righe (titolo/meta/sommario/url/
    match) e `max_len=300`, che con il vecchio taglio riga-per-riga lasciava
    `match:` in testa al chunk successivo (verificato: orfano a max_len 300
    e 350, assente a 200/250/400).
    """
    items = []
    for i in range(6):
        it = Item(
            source="ANSA Economia",
            title=f"Bando {i}",
            url=f"https://www.ansa.it/b/{i}",
            summary="x" * 90,
            published=T0,
            region="Italia",
        )
        items.append(Match(item=it, score=1, hits=["economia", "bando"]))
    txt = render_text(items, "e2e", T0)
    n = _chunker(300)
    chunks = n._chunks(txt)
    assert len(chunks) > 1, "il test deve esercitare davvero la spezzatura"
    for c in chunks:
        prima = c.splitlines()[0].strip()
        assert not prima.startswith(("match:", "http://", "https://")), (
            f"chunk iniziato con riga orfana, senza titolo: {prima!r}"
        )
    assert "".join(chunks) == txt, "la ricomposizione deve essere identica (nessun char perso)"


def test_chunks_scheda_molto_lunga_viene_comunque_limitata():
    """Una scheda singola piu' lunga del limite va spezzata lo stesso."""
    n = _chunker(100)
    long_url = "https://pa.example.it/bando?id=" + "A" * 400
    it = Item(source="Comune", title="Bando " + "x" * 120, url=long_url, published=T0)
    txt = render_text([Match(item=it, score=1, hits=["bando"])], "p", T0)
    chunks = n._chunks(txt)
    assert all(len(c) <= 100 for c in chunks), f"chunk oltre limite: {[len(c) for c in chunks]}"
    assert all(chunks), "nessun chunk vuoto"
    assert "".join(chunks) == txt, "nessun carattere perso"


# --- regressione: titoli brevi della pagina indice non vanno persi ----------

HTML_INDICE_REALE = """
<html><body>
  <nav><a href="/">Home</a></nav>
  <ul class="elenco-bandi">
    <li><a href="/it/bandi/2026/123">Bando contributi digitalizzazione PMI 2026</a></li>
    <li><a href="https://altra.pa.it/avviso/9">Avviso di gara per servizi informatici</a></li>
    <li><a href="/it/bandi/a/1">Bando 2026 per PMI</a></li>
  </ul>
</body></html>
"""


def test_html_css_titolo_sotto_40_char_non_sparisce():
    """Difetto del 18/12/2026 (pagina indice reale servita su HTTP locale).

    `_from_css` passava il testo del link a `_strip_html(..., clean=True)`, che
    applica `_clean_summary`: quella scarta *qualsiasi* stringa sotto i 40
    caratteri, perche' e' pensata per il sommario RSS (boilerplate), non per i
    titoli. Effetto su una pagina indice PA vera: ogni bando con titolo corto
    ("Avviso di gara...", "Bando 2026") svaniva in silenzio, senza errore.

    Il test fissa il comportamento giusto: il titolo viene solo ripulito
    dall'HTML, mai filtrato come se fosse un sommario.
    """
    src = HtmlListSource("Comune", {"url": "https://x.test/", "base_url": "https://x.test"})
    items = src._from_css(HTML_INDICE_REALE, "https://x.test", 50)
    urls = [i.url for i in items]
    assert "https://altra.pa.it/avviso/9" in urls, (
        "titolo di 38 char: spariva con _strip_html(clean=True) (soglia _clean_summary=40)"
    )
    assert "https://x.test/it/bandi/a/1" in urls, "titolo corto 'Bando 2026 per PMI' deve restare"
    assert items[0].title == "Bando contributi digitalizzazione PMI 2026"


def test_html_regex_titolo_sotto_40_char_non_sparisce():
    """Stesso difetto in modalita' regex: `_strip_html(label)` era clean=True."""
    pat = r'<a[^>]+href="(?P<url>[^"]+)"[^>]*>(?P<title>[^<]{2,200})</a>'
    src = HtmlListSource("Comune", {"url": "https://x.test/", "base_url": "https://x.test"})
    items = src._from_regex(HTML_INDICE_REALE, pat, "https://x.test", 50)
    titoli = [i.title for i in items]
    assert "Avviso di gara per servizi informatici" in titoli
    assert "Bando 2026 per PMI" in titoli
