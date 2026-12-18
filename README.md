# CityWeb Food MCP

[![M8ven](https://m8ven.ai/badge/mcp/luidib29-cityweb-food-mcp-c8u8x7)](https://m8ven.ai/mcp/luidib29/cityweb-food-mcp)

Server MCP in Python per costruire siti web su misura per le attività
locali (paninerie, pizzerie, ristoranti, gastronomie, bar e altre attività
di quartiere), con le precauzioni di sicurezza dette in modo onesto.

Lo ha creato Luigi Di Blasi con il progetto City Web: mini-siti a pagina
singola da 290 € (145 € all'inizio, 145 € alla consegna), presentati sul
suo sito di studio Network Lab Italia, dove si prepara per la
certificazione CompTIA Network+:

- Sito: https://networklabitalia.networklabitalia.workers.dev
- Pagina dei siti per attività: https://networklabitalia.networklabitalia.workers.dev/siti-web-per-attivita

Tutti gli strumenti lavorano **solo sul tuo PC, con i dati che gli dai tu**:
niente rete, niente comandi di sistema, niente invii, niente modifiche.
Per questo sono tutti in sola lettura e idempotenti.

## Sicurezza, detta onesta

Nessun sito è sicuro al 100%: chi attacca cerca sempre una via d'entrata.
Questo progetto non promette sicurezza totale. Promette un sito a regola
d'arte, costruito con tutte le precauzioni possibili: HTTPS, header di
sicurezza, componenti minimi, password forti con verifica in due passaggi,
backup, aggiornamenti costanti e controlli dal telefono prima di
pubblicare. Le precauzioni chiudono le porte più usate e rendono il sito
un bersaglio difficile; il rischio si riduce molto, non si azzera.

## Gli strumenti (5)

1. **audit_presenza_online** — voto 0-100 alla presenza online di
   un'attività locale (sito, menu/listino, prezzi, orari, WhatsApp, foto,
   recensioni) e lista ordinata di cosa manca.
2. **menu_a_struttura_pagina** — trasforma un menu o listino in righe
   libere in una struttura pronta per una pagina web, raggruppata per
   categoria. Formato per riga: `Categoria | Nome | Prezzo`. Segnala le
   voci senza prezzo e non inventa nulla.
3. **preventivo_minisito** — preventivo scritto e onesto per il mini-sito
   pagina singola: cosa è incluso, cosa non è incluso, prezzo, pagamenti
   e precauzioni di sicurezza di base.
4. **messaggio_contatto** — unico blocco SMS/WhatsApp pronto da copiare
   per proporre il mini-sito, senza promesse di guadagno. Prepara solo il
   testo: l'invio lo fa sempre una persona, dopo averlo letto.
5. **checklist_precauzioni_sicurezza** — checklist delle precauzioni di
   sicurezza di un sito cliente (HTTPS, header di sicurezza, componenti
   minimi, password forti e verifica in due passaggi, backup,
   aggiornamenti, controlli dal telefono) con il rapporto onesto da
   mostrare al titolare: cosa è a posto, cosa manca in ordine di priorità
   e cosa chiudere prima di pubblicare.

## Come si collega a Network Lab Italia e a City Web

- **Network Lab Italia** è la vetrina: la pagina `/siti-web-per-attivita`
  presenta il servizio, il prezzo e le precauzioni. Audit, preventivo e
  messaggio rimandano a quella pagina.
- **City Web** è il lavoro: questo MCP prepara audit, struttura del menu,
  preventivo, messaggio e checklist di sicurezza. La costruzione e la
  pubblicazione del sito restano azioni umane, con l'ok del titolare e di
  Luigi.
- Lo studio Network+ di Luigi alimenta la parte di sicurezza: le stesse
  materie dell'esame (reti, protocolli, difese) applicate ai siti dei
  clienti, senza promesse impossibili.

## Installazione

Serve Python 3.10 o successivo.

### Windows

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python server.py
```

### Linux e macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py
```

Il server parla su stdio, come prevede MCP: lo avvia il client MCP
(per esempio Claude), non serve tenerlo aperto a mano.

## Esempio di configurazione (Claude Desktop / Claude Code)

```json
{
  "mcpServers": {
    "cityweb-food": {
      "command": "python",
      "args": ["/percorso/della/cartella/cityweb-food-mcp/server.py"]
    }
  }
}
```

Sostituisci il percorso con quello vero sul tuo PC.

## Prove automatiche

```bash
python -m unittest test_server -v
```

Ogni strumento ha almeno una prova. Le prove girano anche su GitHub Actions
(Ubuntu, Windows, macOS) a ogni push.

## Limiti onesti

- L'audit e la checklist usano solo i dati che gli passi: non cercano
  nulla in rete e non sostituiscono un controllo tecnico vero.
- Nessun sito è sicuro al 100%. Le precauzioni riducono il rischio e
  aiutano a ripristinare in fretta, ma non lo azzerano.
- Per siti con pagamenti o dati personali dei clienti servono verifiche
  più profonde e gli adempimenti di legge previsti.
- Per le attività food, gli allergeni vanno dichiarati dall'attività
  secondo la normativa vigente.
- Nessuno strumento invia messaggi, pubblica pagine o promette vendite o
  posizioni su Google.

## Skill per Claude inclusa

Nella cartella `skill-cityweb-food/` trovi la Skill per Claude che guida il
lavoro completo: audit → menu → preventivo → messaggio → checklist di
sicurezza, con le regole oneste (bozza gratuita, prezzo chiaro, sicurezza
senza promesse impossibili, invio sempre umano).

## Licenza

MIT — vedi il file `LICENSE`.
