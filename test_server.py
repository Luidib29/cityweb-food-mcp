"""Prove automatiche per cityweb-food-mcp.

Si lanciano dal PC di Luigi, nella cartella del progetto:
    python -m unittest test_server -v

Ogni strumento ha almeno una prova che lo chiama per nome.
Nessuno strumento usa rete o comandi: le prove girano ovunque.
"""
import unittest

import server
from server import (
    audit_presenza_online,
    checklist_precauzioni_sicurezza,
    menu_a_struttura_pagina,
    messaggio_contatto,
    preventivo_minisito,
)


class TestAudit(unittest.TestCase):
    def test_senza_niente_voto_basso(self):
        r = audit_presenza_online("Panineria Prova", "panineria", False, False, False, False, False, False, False)
        self.assertIn("Voto: 0/100", r)
        self.assertIn("Menu/listino online", r)

    def test_tutto_presente_voto_pieno(self):
        r = audit_presenza_online("Bar Prova", "bar", True, True, True, True, True, True, True)
        self.assertIn("Voto: 100/100", r)
        self.assertIn("Non manca nessuna voce", r)

    def test_parziale(self):
        # sito 25 + orari 15 + whatsapp 10 = 50
        r = audit_presenza_online("Pizzeria Prova", "pizzeria", True, False, False, True, True, False, False)
        self.assertIn("Voto: 50/100", r)

    def test_rimanda_alla_pagina_siti(self):
        r = audit_presenza_online("Panineria Prova", "panineria", False, False, False, False, False, False, False)
        self.assertIn("siti-web-per-attivita", r)


class TestMenu(unittest.TestCase):
    def test_menu_con_categorie(self):
        r = menu_a_struttura_pagina("Panini | Panino classico | 4,50\nPanini | Panino speciale | 6,00\nBevande | Acqua | 1,00")
        self.assertIn("## Panini", r)
        self.assertIn("4,50 €", r)
        self.assertIn("Totale voci lette: 3", r)

    def test_menu_riga_semplice(self):
        r = menu_a_struttura_pagina("Pizza margherita - 7,00")
        self.assertIn("Pizza margherita", r)
        self.assertIn("7,00 €", r)

    def test_prezzo_mancante_segnalato(self):
        r = menu_a_struttura_pagina("Panini | Panino misterioso |")
        self.assertIn("prezzo mancante", r)

    def test_menu_vuoto(self):
        self.assertIn("Errore", menu_a_struttura_pagina(""))


class TestPreventivo(unittest.TestCase):
    def test_prezzo_e_perimetro(self):
        r = preventivo_minisito("Panineria Prova", "panineria", True)
        self.assertIn("290 €", r)
        self.assertIn("145 € all'inizio", r)
        self.assertIn("20 €/mese", r)
        self.assertIn("Non incluso", r)

    def test_sicurezza_onesta(self):
        r = preventivo_minisito("Panineria Prova", "panineria")
        self.assertIn("HTTPS", r)
        self.assertIn("sicuro al 100%", r)
        self.assertIn("siti-web-per-attivita", r)


class TestMessaggio(unittest.TestCase):
    def test_blocco_completo(self):
        r = messaggio_contatto("la vostra panineria", "panineria", "menu e orari non si trovano online", "https://esempio.it/demo")
        self.assertIn("https://esempio.it/demo", r)
        self.assertIn("gratis e senza impegno", r)

    def test_precauzioni_dette_senza_promesse(self):
        r = messaggio_contatto("la vostra panineria", "panineria", "menu e orari non si trovano online", "https://esempio.it/demo")
        self.assertIn("HTTPS", r)
        self.assertIn("sicuro al 100%", r)
        self.assertIn("siti-web-per-attivita", r)

    def test_demo_non_valida(self):
        self.assertIn("Errore", messaggio_contatto("X", "panineria", "manca il menu", "esempio.it"))


class TestSicurezza(unittest.TestCase):
    def test_tutto_a_posto(self):
        r = checklist_precauzioni_sicurezza("Pizzeria Prova", True, True, True, True, True, True, True)
        self.assertIn("Precauzioni a posto: 7/7", r)
        self.assertIn("Tutte le precauzioni", r)

    def test_niente_a_posto_priorita_https(self):
        r = checklist_precauzioni_sicurezza("Pizzeria Prova", False, False, False, False, False, False, False)
        self.assertIn("Precauzioni a posto: 0/7", r)
        self.assertIn("1. HTTPS attivo", r)
        self.assertIn("Prima di pubblicare", r)

    def test_parziale_elenca_solo_i_mancanti(self):
        r = checklist_precauzioni_sicurezza("Bar Prova", True, False, True, False, True, False, True)
        self.assertIn("Precauzioni a posto: 4/7", r)
        self.assertIn("Header di sicurezza", r)
        self.assertIn("OK: HTTPS attivo", r)

    def test_dichiara_sempre_che_non_esiste_sicurezza_totale(self):
        for args in [(True,) * 7, (False,) * 7]:
            r = checklist_precauzioni_sicurezza("Prova", *args)
            self.assertIn("nessun sito è sicuro al 100%", r)

    def test_nota_onesta_sui_dati_dichiarati(self):
        r = checklist_precauzioni_sicurezza("Prova", True, True, True, True, True, True, True)
        self.assertIn("dati dichiarati", r)
        self.assertIn("siti-web-per-attivita", r)


class TestNienteFoodCost(unittest.TestCase):
    """Decisione di Luigi del 18 dicembre 2026: il food cost è fuori dal progetto."""

    def test_strumenti_food_cost_rimossi(self):
        self.assertFalse(hasattr(server, "food_cost_ricetta"))
        self.assertFalse(hasattr(server, "scala_ricetta"))

    def test_cinque_strumenti(self):
        for nome in (
            "audit_presenza_online",
            "menu_a_struttura_pagina",
            "preventivo_minisito",
            "messaggio_contatto",
            "checklist_precauzioni_sicurezza",
        ):
            self.assertTrue(hasattr(server, nome), nome)


if __name__ == "__main__":
    unittest.main()
