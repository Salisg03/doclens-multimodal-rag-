from pathlib import Path
import pymupdf as fitz

PAGES = [
    (
        "Rapport annuel 2025 - Oasis Tech\n\n"
        "Oasis Tech est une startup tunisienne specialisee dans l'IoT agricole.\n"
        "L'entreprise a ete fondee en 2018 a Tunis et emploie 45 personnes.\n"
        "En 2025, la societe a investi 420 000 dinars en recherche et developpement."
    ),
    (
        "Resultats financiers 2025 (Tableau trimestriel)\n\n"
        "Trimestre | Chiffre d'affaires (MDT) | Marge nette | Nouveaux clients\n"
        "T1 2025   | 0,65                     | 12 %        | 14\n"
        "T2 2025   | 0,78                     | 15 %        | 19\n"
        "T3 2025   | 0,85                     | 17 %        | 23\n"
        "T4 2025   | 0,92                     | 20 %        | 31\n\n"
        "Le chiffre d'affaires annuel total 2025 atteint 3,2 millions de dinars,\n"
        "en hausse de 18 % par rapport a 2024."
    ),
    (
        "Fiche produit - Capteur AquaSense v2\n\n"
        "- Autonomie batterie : 24 mois avec panneau solaire integre.\n"
        "- Portee reseau LoRaWAN : 10 km en zone rurale.\n"
        "- Indice de protection : IP67 (etanche a la poussiere et a l'eau).\n"
        "- Garantie constructeur : 2 ans."
    ),
    (
        "Perspectives 2026\n\n"
        "En septembre 2026, Oasis Tech prevoit d'ouvrir un bureau a Sfax\n"
        "et de recruter 10 ingenieurs en intelligence artificielle.\n"
        "L'objectif principal est de reduire la consommation d'eau de 25 %."
    ),
]

OUTPUT = Path(__file__).resolve().parents[1] / "data" / "demo_rapport.pdf"

if __name__ == "__main__":
    OUTPUT.parent.mkdir(exist_ok=True)
    doc = fitz.open()
    for text in PAGES:
        page = doc.new_page()
        page.insert_text((50, 70), text, fontsize=11)
    doc.save(OUTPUT)
    print(f"PDF cree (4 pages) : {OUTPUT}")