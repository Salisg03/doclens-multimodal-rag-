from pathlib import Path

NOT_FOUND = "Je ne trouve pas cette information dans le document."


class Guardrails:
    MAX_FILE_SIZE_MB = 20
    MAX_QUESTION_CHARS = 500

    @classmethod
    def validate_inputs(cls, pdf_path: str, question: str) -> tuple:
        path = Path(pdf_path or "")
        if not path.is_file() or path.suffix.lower() != ".pdf":
            return False, "Veuillez fournir un fichier PDF."
        if path.stat().st_size > cls.MAX_FILE_SIZE_MB * 1024 * 1024:
            return False, f"Le PDF dépasse {cls.MAX_FILE_SIZE_MB} Mo."
        with path.open("rb") as f:
            if b"%PDF" not in f.read(1024):
                return False, "Ce fichier n’est pas un PDF valide."
        if not question or not question.strip():
            return False, "Veuillez saisir une question."
        if len(question) > cls.MAX_QUESTION_CHARS:
            return False, f"Question limitée à {cls.MAX_QUESTION_CHARS} caractères."
        return True, "OK"

    @staticmethod
    def postprocess_answer(raw_answer: str) -> tuple:
        answer = (raw_answer or "").strip()
        if not answer:
            return NOT_FOUND, "empty"
        if "ne trouve pas cette information" in answer.lower():
            return answer, "not_found"
        return answer, "ok"
