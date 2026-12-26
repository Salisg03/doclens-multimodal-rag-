import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from application.rag_pipeline import RAGPipeline

# Format : (nom_du_pdf_dans_data, question, mot_cle_attendu, page_attendue)
# Mets None pour mot_cle_attendu et page_attendue si l'info est absente du PDF.
# Pour utiliser tes propres PDF : copie-les dans le dossier data/ et change le nom ci-dessous.
CASES = [
    ("demo_rapport.pdf", "En quelle annee l'entreprise a-t-elle ete fondee ?", "2018", 1),
    ("demo_rapport.pdf", "Combien de personnes emploie la societe ?", "45", 1),
    ("demo_rapport.pdf", "Quel montant a ete investi en recherche et developpement en 2025 ?", "420 000", 1),
    ("demo_rapport.pdf", "Quel etait le chiffre d'affaires au T3 2025 ?", "0,85", 2),
    ("demo_rapport.pdf", "Combien de nouveaux clients ont ete acquis au T4 2025 ?", "31", 2),
    ("demo_rapport.pdf", "Quel est le chiffre d'affaires annuel total 2025 ?", "3,2", 2),
    ("demo_rapport.pdf", "Quelle est l'autonomie de la batterie du capteur AquaSense v2 ?", "24 mois", 3),
    ("demo_rapport.pdf", "Dans quelle ville le nouveau bureau ouvrira-t-il en 2026 ?", "Sfax", 4),
    ("demo_rapport.pdf", "Qui est le directeur general d'Oasis Tech ?", None, None),
    ("demo_rapport.pdf", "Quel est le prix de vente du capteur AquaSense v2 ?", None, None),
]

if __name__ == "__main__":
    data_dir = ROOT / "data"
    pipeline = RAGPipeline()
    results = []

    for i, (pdf_name, question, keyword, page) in enumerate(CASES, start=1):
        pdf_path = data_dir / pdf_name
        if not pdf_path.exists():
            sys.exit(f"Fichier introuvable : {pdf_path}. Copiez votre PDF dans data/ ou lancez create_demo_pdf.py")

        r = pipeline.run(str(pdf_path), question)

        # Normalise les espaces insécables (\u202f) générés par le LLM
        clean_answer = " ".join(r.answer.split())
        ok = (r.status == "not_found") if keyword is None else (
            r.status == "ok" and keyword.lower() in clean_answer.lower()
        )

        results.append({
            "id": i,
            "pdf": pdf_name,
            "question": question,
            "expected": keyword or "Information absente",
            "answer": clean_answer,
            "status": r.status,
            "correct": ok,
            "page_found": None if page is None else any(s.chunk.page_num == page for s in r.sources),
            "timings_ms": r.timings_ms,
        })
        print(f"[{i:02d}/10]", "OK   " if ok else "ECHEC", f"[{pdf_name}] -", question)
        print("        ->", clean_answer)

    out = data_dir / "results_v1.json"
    out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nScore : {sum(x['correct'] for x in results)}/{len(results)} -> {out}")