"""CityWeb Food MCP — siti web per attività locali, costruiti con precauzioni.

Autore: Luigi Di Blasi (City Web). Progetto collegato a Network Lab Italia
(https://networklabitalia.networklabitalia.workers.dev/siti-web-per-attivita),
dove Luigi studia per la certificazione CompTIA Network+ e presenta i siti
web su misura per le attività locali.

Tutti gli strumenti lavorano solo sul PC, con i dati che riceve l'utente:
niente rete, niente comandi di sistema, niente invii, niente modifiche.
Per questo ogni strumento è in sola lettura e idempotente.

Onestà sulla sicurezza: nessun sito è sicuro al 100%. Chi attacca cerca
sempre una via d'entrata. Le precauzioni giuste (HTTPS, header di sicurezza,
componenti minimi, password forti con verifica in due passaggi, backup,
aggiornamenti) riducono molto il rischio e rendono il sito più difficile da
colpire, ma non lo azzerano. Gli strumenti qui sotto preparano la checklist
e il rapporto da mostrare al cliente, senza promesse impossibili.
"""
import re

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

# Sola lettura locale: nessun comando, nessuna rete, nessun effetto esterno.
LETTURA_LOCALE = ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
)

mcp = MCPServer("CityWeb-Food")

PREZZO_MINISITO = 290
ASSISTENZA_MESE = 20

PAGINA_SITI = "https://networklabitalia.networklabitalia.workers.dev/siti-web-per-attivita"


def _euro(valore: float) -> str:
    return f"{valore:.2f} €".replace(".", ",")


def _numero(testo: str) -> float | None:
    """Legge un numero scritto in italiano o inglese: '4,50', '4.50', '€ 4,50'."""
    pulito = testo.strip().replace("€", "").replace(" ", "")
    if not pulito:
        return None
    if "," in pulito and "." in pulito:
        pulito = pulito.replace(".", "").replace(",", ".")
    elif "," in pulito:
        pulito = pulito.replace(",", ".")
    try:
        return float(pulito)
    except ValueError:
        return None


def _righe(testo: str) -> list[str]:
    return [r.strip() for r in (testo or "").splitlines() if r.strip()]


@mcp.tool(annotations=LETTURA_LOCALE)
def audit_presenza_online(
    nome_attivita: str,
    tipo_attivita: str,
    ha_sito: bool,
    ha_menu_online: bool,
    ha_prezzi_online: bool,
    ha_orari_online: bool,
    ha_whatsapp: bool,
    ha_foto: bool,
    ha_recensioni: bool,
) -> str:
    """[1/5 - Audit] Dà un voto 0-100 alla presenza online di un'attività
    locale e dice, in ordine, cosa manca e cosa correggere prima. Usa solo
    i dati passati: non cerca nulla in rete."""
    nome = (nome_attivita or "").strip() or "Attività senza nome"
    tipo = (tipo_attivita or "").strip() or "attività locale"
    voci = [
        ("Sito web proprio", ha_sito, 25, "senza sito, chi cerca dal telefono trova solo indirizzo e numero"),
        ("Menu/listino online", ha_menu_online, 20, "il cliente non sa cosa può ordinare o comprare"),
        ("Prezzi online", ha_prezzi_online, 15, "il cliente non sa quanto spende e rimanda la scelta"),
        ("Orari online", ha_orari_online, 15, "il cliente non sa se è aperto adesso"),
        ("WhatsApp per ordini/prenotazioni", ha_whatsapp, 10, "manca il canale più veloce per ordinare dal telefono"),
        ("Foto dei prodotti", ha_foto, 10, "senza foto il prodotto non si vende a colpo d'occhio"),
        ("Recensioni visibili", ha_recensioni, 5, "senza recensioni manca la prova che altri si sono trovati bene"),
    ]
    voto = sum(punti for _, presente, punti, _ in voci if presente)
    manca = [(nome_voce, perche) for nome_voce, presente, _, perche in voci if not presente]
    if voto >= 80:
        giudizio = "Presenza online buona: serve solo rifinire."
    elif voto >= 50:
        giudizio = "Presenza online incompleta: i clienti trovano qualcosa, ma non tutto."
    elif voto >= 25:
        giudizio = "Presenza online debole: i clienti trovano poco e devono telefonare per sapere."
    else:
        giudizio = "Presenza online quasi assente: chi cerca dal telefono non trova le informazioni per decidere."
    righe = [
        f"Audit presenza online — {nome} ({tipo})",
        f"Voto: {voto}/100",
        giudizio,
        "",
    ]
    if manca:
        righe.append("Cosa manca, in ordine di importanza:")
        for i, (nome_voce, perche) in enumerate(manca, 1):
            righe.append(f"{i}. {nome_voce}: {perche}.")
        righe.append("")
        righe.append(
            "Prima correzione consigliata: una pagina singola con menu/listino, prezzi, orari "
            "e pulsanti Chiama/WhatsApp, costruita con le precauzioni di sicurezza di base. "
            f"È il pacchetto City Web da {PREZZO_MINISITO} € (metà all'inizio, metà alla consegna), "
            f"presentato su Network Lab Italia: {PAGINA_SITI}"
        )
    else:
        righe.append("Non manca nessuna voce dell'audit. Prossimo passo: aggiornare foto e menu/listino quando cambiano.")
    righe.append("")
    righe.append("Nota onesta: il voto misura le informazioni trovabili online, non la qualità dei prodotti o del servizio.")
    return "\n".join(righe)


@mcp.tool(annotations=LETTURA_LOCALE)
def menu_a_struttura_pagina(menu_testo: str) -> str:
    """[2/5 - Menu] Trasforma un menu o listino scritto in righe libere in
    una struttura pronta per una pagina web, raggruppata per categoria.
    Formato per riga: 'Categoria | Nome | Prezzo' oppure 'Nome - 4,50'.
    Segnala righe senza prezzo. Non inventa voci né prezzi."""
    righe = _righe(menu_testo)
    if not righe:
        return "Errore: menu vuoto. Incolla almeno una riga, per esempio 'Panini | Panino classico | 4,50'."
    categorie: dict[str, list[tuple[str, float | None]]] = {}
    senza_prezzo: list[str] = []
    for riga in righe:
        parti = [p.strip() for p in re.split(r"[|;]", riga)]
        categoria = "Varie"
        nome = riga
        prezzo = None
        if len(parti) >= 3:
            categoria, nome = parti[0] or "Varie", parti[1]
            prezzo = _numero(parti[2])
        elif len(parti) == 2:
            if _numero(parti[1]) is not None:
                nome = parti[0]
                prezzo = _numero(parti[1])
            else:
                categoria, nome = parti[0] or "Varie", parti[1]
        else:
            m = re.match(r"^(.*?)[\s\-–—:]+€?\s*(\d+[.,]?\d*)\s*€?$", riga)
            if m:
                nome = m.group(1).strip()
                prezzo = _numero(m.group(2))
        categorie.setdefault(categoria, []).append((nome, prezzo))
        if prezzo is None:
            senza_prezzo.append(nome)
    out = ["Struttura pagina dal menu (dati tuoi, niente inventato):", ""]
    totale = 0
    for categoria, voci in categorie.items():
        out.append(f"## {categoria}")
        for nome, prezzo in voci:
            totale += 1
            out.append(f"- {nome}: {_euro(prezzo)}" if prezzo is not None else f"- {nome}: prezzo mancante")
        out.append("")
    out.append(f"Totale voci lette: {totale}. Categorie: {len(categorie)}.")
    if senza_prezzo:
        out.append("Da completare prima di pubblicare (prezzo mancante): " + ", ".join(senza_prezzo) + ".")
    out.append("Promemoria: per la pagina servono anche orari, telefono/WhatsApp e foto. Per le attività food, gli allergeni vanno dichiarati dall'attività secondo la normativa vigente.")
    return "\n".join(out)


@mcp.tool(annotations=LETTURA_LOCALE)
def preventivo_minisito(nome_attivita: str, tipo_attivita: str, con_assistenza: bool = False) -> str:
    """[3/5 - Preventivo] Prepara un preventivo scritto e onesto per il
    mini-sito pagina singola City Web: cosa è incluso, cosa non è incluso,
    prezzo, pagamenti e precauzioni di sicurezza di base. Non promette
    vendite, posizionamento su Google né sicurezza totale."""
    nome = (nome_attivita or "").strip() or "la tua attività"
    tipo = (tipo_attivita or "").strip() or "attività locale"
    out = [
        f"Preventivo mini-sito — {nome} ({tipo})",
        "",
        f"Prezzo: {PREZZO_MINISITO} € una tantum ({PREZZO_MINISITO // 2} € all'inizio, {PREZZO_MINISITO // 2} € alla consegna)",
    ]
    if con_assistenza:
        out.append(f"Assistenza facoltativa: {ASSISTENZA_MESE} €/mese (aggiornamenti menu/listino, orari, foto e controlli di sicurezza)")
    out += [
        "",
        "Incluso:",
        "- Pagina singola pensata per il telefono: menu/listino con prezzi, orari, foto",
        "- Pulsanti Chiama ora e WhatsApp sempre visibili",
        "- Testi scritti con intelligenza artificiale e revisionati da una persona vera",
        "- Precauzioni di sicurezza di base: HTTPS attivo, header di sicurezza, componenti minimi, backup e aggiornamenti impostati",
        "- Controllo finale dal telefono, come lo vedrà il cliente, prima della consegna",
        "- Prima bozza gratuita e senza impegno, da vedere prima di decidere",
        "",
        "Sicurezza, detta onesta: nessun sito è sicuro al 100%, perché chi attacca cerca sempre una via d'entrata. Le precauzioni qui sopra riducono molto il rischio e rendono il sito più difficile da colpire, ma non lo azzerano. Chi promette sicurezza totale non dice la verità.",
        "",
        "Non incluso:",
        "- Vendite online, pagamenti e prenotazioni automatiche",
        "- Pubblicità a pagamento e promesse di posizione su Google (nessuno può garantirle onestamente)",
        "- Foto professionali: usiamo le foto fornite dall'attività",
        "",
        "Cosa serve dall'attività: menu/listino con prezzi, orari veri, foto dei prodotti e numero WhatsApp.",
        f"Presentazione del servizio: {PAGINA_SITI}",
    ]
    return "\n".join(out)


@mcp.tool(annotations=LETTURA_LOCALE)
def messaggio_contatto(
    nome_attivita: str,
    tipo_attivita: str,
    mancanza_principale: str,
    demo_url: str,
) -> str:
    """[4/5 - Messaggio] Prepara un unico blocco SMS/WhatsApp pronto da
    copiare per proporre il mini-sito a un'attività locale: onesto, senza
    promesse di guadagno, con la bozza gratuita e le precauzioni di
    sicurezza dette senza esagerare. Lo strumento prepara solo il testo:
    l'invio lo fa sempre una persona, dopo averlo letto."""
    nome = (nome_attivita or "").strip() or "la vostra attività"
    tipo = (tipo_attivita or "").strip() or "attività"
    mancanza = (mancanza_principale or "").strip() or "menu e orari non si trovano online"
    demo = (demo_url or "").strip()
    if not demo.startswith(("http://", "https://")):
        return "Errore: serve l'indirizzo completo della demo, che inizia con https:// (esempio: https://luidib29.github.io/cityweb/demo-pizzeria.html)."
    return (
        f"Buongiorno, sono Luigi Di Blasi, di Barcellona Pozzo di Gotto. Sto creando pagine web "
        f"su misura per le attività locali con il progetto City Web, presentato sul mio sito "
        f"Network Lab Italia ({PAGINA_SITI}). Ho cercato {nome} online e ho trovato "
        f"che {mancanza}: chi vi cerca dal telefono non trova le informazioni per decidere. "
        f"Vi lascio un esempio già online di come potrebbe essere una pagina per una {tipo}, "
        f"con menu e prezzi, orari e pulsanti per chiamare e scrivere su WhatsApp: {demo} "
        f"(nome, prodotti e prezzi nella demo sono di esempio). La pagina viene costruita con le "
        f"precauzioni di sicurezza di base, come HTTPS e aggiornamenti: nessun sito è sicuro al "
        f"100%, ma le precauzioni giuste rendono molto più difficile colpire il vostro. "
        f"Se vi fa piacere, vi preparo gratis e senza impegno una prima bozza con il vostro menu "
        f"e le vostre foto, così la vedete prima di decidere. Mi dite pure. Grazie e buon lavoro!"
    )


@mcp.tool(annotations=LETTURA_LOCALE)
def checklist_precauzioni_sicurezza(
    nome_attivita: str,
    https_attivo: bool,
    header_sicurezza: bool,
    componenti_minimi: bool,
    password_forti_e_2fa: bool,
    backup_regolari: bool,
    aggiornamenti_costanti: bool,
    controlli_dal_telefono: bool,
) -> str:
    """[5/5 - Sicurezza] Genera la checklist delle precauzioni di sicurezza
    di un sito cliente e il rapporto onesto da mostrare al titolare: cosa è
    già a posto, cosa manca in ordine di priorità e cosa fare prima di
    pubblicare. Dichiara sempre che nessun sito è sicuro al 100%. Usa solo
    i dati passati: non controlla nulla in rete."""
    nome = (nome_attivita or "").strip() or "Sito senza nome"
    voci = [
        (
            "HTTPS attivo con certificato che si rinnova da solo",
            https_attivo,
            "senza HTTPS i dati viaggiano in chiaro e il browser mostra l'avviso 'non sicuro'",
            "attiva il certificato gratuito del provider e forza il passaggio da http a https",
        ),
        (
            "Header di sicurezza (HSTS, X-Content-Type-Options, Referrer-Policy, Content-Security-Policy)",
            header_sicurezza,
            "senza header il browser applica meno protezioni contro attacchi comuni",
            "imposta gli header di sicurezza nelle regole del sito e ricontrolla con uno strumento di verifica",
        ),
        (
            "Componenti minimi: solo le parti che servono davvero",
            componenti_minimi,
            "ogni componente o plugin in più è una possibile porta d'entrata in più",
            "rimuovi temi, plugin e servizi non usati; tieni solo ciò che serve alla pagina",
        ),
        (
            "Password forti e verifica in due passaggi (2FA) sugli account",
            password_forti_e_2fa,
            "una password debole o riusata è la via d'entrata più semplice",
            "password lunghe e diverse per hosting, pannello e email; attiva la verifica in due passaggi ovunque si può",
        ),
        (
            "Backup regolari, con prova di ripristino",
            backup_regolari,
            "senza backup, un guasto o un attacco può cancellare il lavoro in un attimo",
            "backup automatici del sito e dei dati, con una prova vera di ripristino almeno una volta",
        ),
        (
            "Aggiornamenti costanti di piattaforma e componenti",
            aggiornamenti_costanti,
            "i componenti vecchi hanno falle conosciute che chi attacca prova per prime",
            "aggiorna piattaforma e componenti appena escono le correzioni; controlla almeno una volta al mese",
        ),
        (
            "Controlli dal telefono prima di pubblicare",
            controlli_dal_telefono,
            "il cliente guarda il sito dal telefono: link rotti o pulsanti scomodi fanno perdere ordini",
            "apri il sito dal telefono come un cliente vero: pulsanti Chiama/WhatsApp, menu, prezzi, orari e velocità",
        ),
    ]
    fatte = [(titolo,) for titolo, presente, _, _ in voci if presente]
    mancanti = [(titolo, perche, azione) for titolo, presente, perche, azione in voci if not presente]
    out = [
        f"Checklist precauzioni di sicurezza — {nome}",
        f"Precauzioni a posto: {len(fatte)}/{len(voci)}",
        "",
        "La verità sulla sicurezza: nessun sito è sicuro al 100%. Chi attacca cerca sempre una via d'entrata, e una promessa di sicurezza totale sarebbe falsa. Queste precauzioni servono a chiudere le porte più usate, a rendere il sito un bersaglio difficile e a poterlo ripristinare in fretta se qualcosa va storto.",
        "",
    ]
    if fatte:
        out.append("Già a posto:")
        for (titolo,) in fatte:
            out.append(f"- OK: {titolo}")
        out.append("")
    if mancanti:
        out.append("Da sistemare, in ordine di priorità:")
        for i, (titolo, perche, azione) in enumerate(mancanti, 1):
            out.append(f"{i}. {titolo}")
            out.append(f"   Perché conta: {perche}.")
            out.append(f"   Cosa fare: {azione}.")
        out.append("")
        out.append("Prima di pubblicare: chiudi almeno HTTPS, password con verifica in due passaggi e backup. Il resto può seguire subito dopo, ma non va dimenticato.")
    else:
        out.append("Tutte le precauzioni della checklist risultano a posto. Restano i controlli periodici: aggiornamenti, backup e una verifica dal telefono a ogni modifica importante.")
    out += [
        "",
        "Nota onesta: questa checklist nasce dai dati dichiarati, non da un controllo tecnico in rete. Per un sito con pagamenti o dati personali dei clienti servono verifiche più profonde e gli adempimenti di legge previsti.",
        f"Come presentiamo il servizio: {PAGINA_SITI}",
    ]
    return "\n".join(out)


def main() -> None:
    """Entrypoint console: avvia il server MCP su stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
