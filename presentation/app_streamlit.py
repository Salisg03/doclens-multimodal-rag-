import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from application.rag_pipeline import RAGPipeline
from infrastructure.vector_store import MODEL_NAME, FAISSVectorStore


@st.cache_resource(show_spinner="Chargement du modèle d’embeddings…")
def load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


st.set_page_config(page_title="Assistant PDF", page_icon="📄")
st.title("Assistant PDF")
uploaded = st.file_uploader("Document PDF (20 Mo maximum)", type="pdf")
question = st.text_input("Votre question", max_chars=500)

if st.button("Poser la question", type="primary"):
    if not uploaded or not question.strip():
        st.warning("Ajoutez un PDF et saisissez une question.")
        st.stop()
    try:
        if "pipeline" not in st.session_state:  # un index par utilisateur
            st.session_state.pipeline = RAGPipeline(
                vector_store=FAISSVectorStore(load_model()))
    except Exception as exc:
        st.error(str(exc))
        st.stop()

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "document.pdf"
        path.write_bytes(uploaded.getvalue())
        with st.spinner("Recherche de la réponse…"):
            response = st.session_state.pipeline.run(str(path), question)

    if response.status in ("invalid_input", "no_text", "error"):
        st.error(response.answer)
    elif response.status == "not_found":
        st.warning(response.answer)
    else:
        st.success(response.answer)
        if response.sources:
            pages = sorted({r.chunk.page_num for r in response.sources})
            st.caption("Pages consultées : " + ", ".join(map(str, pages)))
            for r in response.sources:
                with st.expander(f"Page {r.chunk.page_num}, score {r.score:.2f}"):
                    st.text(r.chunk.text)
        st.caption(" | ".join(f"{k} : {v:.0f} ms" for k, v in response.timings_ms.items()))
