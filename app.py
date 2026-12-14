"""NEXORA — Local AI-Powered Document Intelligence Platform."""

from __future__ import annotations

import hashlib
import os

from datetime import datetime
from pathlib import Path
from typing import Any, Sequence

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

from theme import COLORS, inject_global_css

from components import (
    render_badge,
    render_chat_message,
    render_empty_state,
    render_hero_header,
    render_metric_card,
    render_profile_chip,
    render_section_header,
    render_sidebar_brand,
    render_source_citations,
    render_status_card,
)

from data import (
    load_document_inventory,
    load_query_activity,
    load_workspace_metrics,
    invalidate_document_cache,
    invalidate_activity_cache,
)

from src.ingestion.document_indexer import index_pdf_file


# =========================================================
# APPLICATION CONFIGURATION
# =========================================================

ROOT_DIR = Path(__file__).resolve().parent

# Load local environment configuration before AI initialization.
load_dotenv(ROOT_DIR / ".env", override=False)

DATA_DIR = ROOT_DIR / "data"
PDF_DIR = DATA_DIR / "pdfs"
SAMPLE_PDF_DIR = DATA_DIR / "sample_pdfs"

APP_NAME = "NEXORA"
DEFAULT_TOP_K = 5

NAVIGATION = {
    "Overview": "◈  Overview",
    "Knowledge Base": "▤  Knowledge Base",
    "AI Assistant": "✦  AI Assistant",
    "Settings": "⚙  Settings",
}

ACTIVITY_RANGES = {
    "7D": 7,
    "30D": 30,
    "90D": 90,
}


# =========================================================
# STREAMLIT INITIALIZATION
# =========================================================

st.set_page_config(
    page_title="NEXORA | Document Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_global_css()


# =========================================================
# SESSION STATE
# =========================================================

def initialize_session_state() -> None:
    """Initialize persistent interactive application state."""

    defaults = {
        "navigation": NAVIGATION["Overview"],
        "chat_history": [],
        "activity_range": "7D",
        "uploaded_files": [],
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# =========================================================
# LOCAL SERVICE INITIALIZATION
# =========================================================

@st.cache_resource(show_spinner=False)
def get_embedding_engine() -> Any:
    """Load and cache the local document embedding engine."""

    from src.embeddings.embedder import EmbeddingEngine

    return EmbeddingEngine()


@st.cache_resource(show_spinner=False)
def get_vector_store() -> Any:
    """Connect to and cache the persistent ChromaDB collection."""

    from src.vectorstore.chroma_store import ChromaVectorStore

    return ChromaVectorStore()


@st.cache_resource(show_spinner=False)
def get_llm_client() -> Any:
    """Initialize and cache the locally hosted language model client."""

    from src.llm.llm_client import LLMClient

    return LLMClient()


@st.cache_resource(show_spinner=False)
def get_rag_pipeline() -> Any:
    """Construct the complete cached NEXORA RAG pipeline."""

    from src.rag.retriever import DocumentRetriever
    from src.rag.prompt_builder import PromptBuilder
    from src.rag.answer_generator import RAGAnswerGenerator
    from src.rag.rag_pipeline import RAGPipeline

    retriever = DocumentRetriever(
        embedding_engine=get_embedding_engine(),
        vector_store=get_vector_store(),
    )

    answer_generator = RAGAnswerGenerator(
        llm_client=get_llm_client(),
        prompt_builder=PromptBuilder(),
    )

    return RAGPipeline(
        retriever=retriever,
        answer_generator=answer_generator,
    )


# =========================================================
# DOCUMENT UTILITIES
# =========================================================

def get_document_paths() -> list[Path]:
    """Return available PDF files in the workspace."""

    if not DATA_DIR.exists():
        return []

    return sorted(
        path
        for path in DATA_DIR.rglob("*.pdf")
        if path.is_file()
    )


def get_document_count() -> int:
    """Return the cached number of available PDF documents."""

    documents = load_document_inventory(str(DATA_DIR))

    return len(documents)


def get_indexed_chunk_count() -> int:
    """Return the number of chunks stored in ChromaDB."""

    try:
        return int(get_vector_store().count())

    except Exception:
        return 0


def save_uploaded_pdfs(
    uploaded_files: Sequence[Any],
) -> tuple[list[str], list[str]]:
    """Validate and save uploaded PDFs without overwriting existing files."""

    PDF_DIR.mkdir(parents=True, exist_ok=True)

    saved_files: list[str] = []
    skipped_files: list[str] = []

    existing_hashes: set[str] = set()

    # Calculate hashes of previously uploaded PDFs.
    for existing_file in PDF_DIR.glob("*.pdf"):
        try:
            existing_hashes.add(
                hashlib.sha256(
                    existing_file.read_bytes()
                ).hexdigest()
            )

        except OSError:
            continue

    for uploaded_file in uploaded_files:

        original_name = Path(uploaded_file.name).name

        if Path(original_name).suffix.lower() != ".pdf":
            skipped_files.append(
                f"{original_name}: Unsupported file type."
            )
            continue

        content = uploaded_file.getvalue()

        if not content:
            skipped_files.append(
                f"{original_name}: File is empty."
            )
            continue

        if b"%PDF-" not in content[:1024]:
            skipped_files.append(
                f"{original_name}: File does not appear to be a valid PDF."
            )
            continue

        file_hash = hashlib.sha256(content).hexdigest()

        if file_hash in existing_hashes:
            skipped_files.append(
                f"{original_name}: Duplicate file."
            )
            continue

        original_path = Path(original_name)
        target_path = PDF_DIR / original_path.name

        # Avoid overwriting existing files.
        suffix = 1

        while target_path.exists():
            target_path = PDF_DIR / (
                f"{original_path.stem}_{suffix}"
                f"{original_path.suffix}"
            )

            suffix += 1

        try:
            target_path.write_bytes(content)

            saved_files.append(target_path.name)
            existing_hashes.add(file_hash)

        except OSError as error:
            skipped_files.append(
                f"{original_name}: Could not save file ({error})."
            )

    return saved_files, skipped_files


# =========================================================
# ACTIVITY DATA
# =========================================================

def get_activity_frame(days: int) -> pd.DataFrame:
    """Return cached query activity for the selected time range."""

    return load_query_activity(
        chat_history=st.session_state.chat_history,
        days=days,
    )


# =========================================================
# SIDEBAR
# =========================================================

def render_sidebar() -> str:
    """Render the application sidebar and return the active page."""

    with st.sidebar:

        render_sidebar_brand()

        st.divider()

        st.caption("WORKSPACE")

        selected_navigation = st.radio(
            "Navigate",
            options=list(NAVIGATION.values()),
            key="navigation",
            label_visibility="collapsed",
        )

        active_page = next(
            (
                page
                for page, label in NAVIGATION.items()
                if label == selected_navigation
            ),
            "Overview",
        )

        st.divider()

        st.markdown(
            '<div class="nx-eyebrow">LOCAL AI ENGINE</div>',
            unsafe_allow_html=True,
        )

        st.caption("Qwen 3 · BGE Embeddings · ChromaDB")

        try:
            chunk_count = get_indexed_chunk_count()

            render_status_card(
                label="Vector database",
                status="Connected",
                variant="success",
                icon="◉",
            )

            st.caption(
                f"{chunk_count:,} indexed chunks"
            )

        except Exception:
            render_status_card(
                label="Vector database",
                status="Unavailable",
                variant="danger",
                icon="◉",
            )

        st.divider()

        render_profile_chip(
            user_name="Workspace User",
            role="Local AI workspace",
            avatar="N",
        )

        st.caption("NEXORA · Local-first intelligence")

    return active_page


# =========================================================
# DASHBOARD
# =========================================================

def render_activity_chart() -> None:
    """Display the current session's question activity trend."""

    render_section_header(
        title="Query activity",
        description="Your document assistant usage over time.",
    )

    selected_range = st.radio(
        "Time range",
        options=list(ACTIVITY_RANGES.keys()),
        horizontal=True,
        key="activity_range",
        label_visibility="collapsed",
    )

    days = ACTIVITY_RANGES[selected_range]

    frame = get_activity_frame(days)

    if int(frame["Questions"].sum()) == 0:

        render_empty_state(
            title="Your activity starts here",
            description=(
                "Ask your first question in the AI Assistant "
                "to see your query activity over time."
            ),
            icon="◷",
        )

        return

    figure = go.Figure()

    figure.add_trace(
        go.Scatter(
            x=frame["Date"],
            y=frame["Questions"],
            mode="lines+markers",
            name="Questions",
            line={
                "color": COLORS["cyan"],
                "width": 3,
                "shape": "spline",
            },
            marker={
                "color": COLORS["violet"],
                "size": 7,
            },
            fill="tozeroy",
            fillcolor="rgba(124, 92, 255, 0.12)",
            hovertemplate=(
                "<b>%{x|%d %b %Y}</b><br>"
                "Questions: %{y}<extra></extra>"
            ),
        )
    )

    figure.update_layout(
        height=300,
        margin={
            "l": 8,
            "r": 8,
            "t": 12,
            "b": 8,
        },
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={
            "family": "Inter, sans-serif",
            "color": COLORS["text_secondary"],
        },
        showlegend=False,
        hovermode="x unified",
        xaxis={
            "showgrid": False,
            "zeroline": False,
            "showline": False,
            "tickformat": "%d %b",
            "color": COLORS["text_secondary"],
        },
        yaxis={
            "showgrid": True,
            "gridcolor": "rgba(148, 163, 184, 0.12)",
            "zeroline": False,
            "rangemode": "tozero",
            "color": COLORS["text_secondary"],
            "title": None,
        },
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
        config={"displayModeBar": False},
    )


def render_overview() -> None:
    """Render the NEXORA workspace overview dashboard."""

    render_hero_header(
        user_name="there",
        summary=(
            "Search, understand and interact with your documents "
            "through locally hosted AI."
        ),
    )

    st.write("")

    workspace_metrics = load_workspace_metrics(
        data_root=str(DATA_DIR),
        chat_history=st.session_state.chat_history,
    )

    document_count = workspace_metrics["document_count"]
    question_count = workspace_metrics["question_count"]

    chunk_count = get_indexed_chunk_count()

    sparkline = get_activity_frame(7)["Questions"].tolist()

    metric_columns = st.columns(4)

    metrics = [
        {
            "label": "PDF documents",
            "value": document_count,
            "icon": "▤",
            "delta": "Workspace files",
        },
        {
            "label": "Indexed chunks",
            "value": chunk_count,
            "icon": "◈",
            "delta": "ChromaDB records",
        },
        {
            "label": "Questions asked",
            "value": question_count,
            "icon": "✦",
            "delta": "Current session",
            "sparkline": sparkline,
        },
        {
            "label": "AI runtime",
            "value": "LOCAL",
            "icon": "⌘",
            "delta": "LM Studio",
        },
    ]

    for index, (column, metric) in enumerate(
        zip(metric_columns, metrics),
        start=1,
    ):
        with column:

            render_metric_card(
                label=metric["label"],
                value=metric["value"],
                icon=metric["icon"],
                delta=metric["delta"],
                positive=True,
                sparkline=metric.get("sparkline"),
                stagger=index,
            )

    st.write("")

    chart_column, action_column = st.columns(
        [1.7, 1],
        gap="large",
    )

    with chart_column:

        with st.container(border=True):
            render_activity_chart()

    with action_column:

        render_section_header(
            title="Workspace actions",
            description="Continue working with your documents.",
        )

        with st.container(border=True):

            st.markdown(
                """
                <div class="nx-icon-orb">✦</div>
                <h3>Ask NEXORA</h3>
                <p>
                    Find answers across your indexed PDF collection.
                </p>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "Open AI Assistant →",
                type="primary",
                use_container_width=True,
                key="open_assistant",
            ):

                st.session_state.navigation = NAVIGATION["AI Assistant"]
                st.rerun()

        with st.container(border=True):

            st.markdown(
                """
                <div class="nx-icon-orb">▤</div>
                <h3>Manage documents</h3>
                <p>
                    Review PDFs available in your local workspace.
                </p>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "View knowledge base →",
                use_container_width=True,
                key="open_documents",
            ):

                st.session_state.navigation = NAVIGATION["Knowledge Base"]
                st.rerun()


# =========================================================
# KNOWLEDGE BASE
# =========================================================

def render_knowledge_base() -> None:
    """Render PDF uploads, automatic indexing, and document inventory."""

    render_section_header(
        title="Knowledge Base",
        description=(
            "Manage the PDF documents available in your "
            "NEXORA workspace."
        ),
        eyebrow="DOCUMENT MANAGEMENT",
    )

    with st.container(border=True):

        st.markdown(
            """
            <div class="nx-icon-orb">↑</div>
            <h3>Upload PDF documents</h3>
            <p>
                Add PDF files to your local workspace.
                NEXORA automatically processes and indexes
                uploaded documents for AI-powered retrieval.
            </p>
            """,
            unsafe_allow_html=True,
        )

        with st.form(
            "pdf_upload_form",
            clear_on_submit=True,
        ):

            uploaded_files = st.file_uploader(
                "Choose PDF files",
                type=["pdf"],
                accept_multiple_files=True,
                key="pdf_uploader",
                help="Only PDF files are accepted.",
            )

            submitted = st.form_submit_button(
                "Upload and index documents",
                type="primary",
                use_container_width=True,
            )

            if submitted:

                if not uploaded_files:
                    st.warning("Choose at least one PDF file.")

                else:

                    saved, skipped = save_uploaded_pdfs(
                        uploaded_files
                    )

                    if saved:

                        st.session_state.uploaded_files.extend(saved)

                        invalidate_document_cache()

                        st.success(
                            f"{len(saved)} PDF file(s) saved successfully."
                        )

                        embedding_engine = None
                        vector_store = None

                        for filename in saved:

                            pdf_path = PDF_DIR / filename

                            try:

                                with st.spinner(
                                    f"Processing and indexing {filename}..."
                                ):

                                    if embedding_engine is None:
                                        embedding_engine = get_embedding_engine()

                                    if vector_store is None:
                                        vector_store = get_vector_store()

                                    result = index_pdf_file(
                                        pdf_path=pdf_path,
                                        embedder=embedding_engine,
                                        vector_store=vector_store,
                                    )

                                st.success(
                                    f"Successfully indexed {filename}"
                                )

                                st.caption(
                                    f"Pages processed: "
                                    f"{result['pages_processed']} | "
                                    f"Chunks created: "
                                    f"{result['chunks_created']} | "
                                    f"Chunks indexed: "
                                    f"{result['chunks_indexed']}"
                                )

                            except Exception as error:

                                st.error(
                                    f"Indexing failed for {filename}: {error}"
                                )

                                st.warning(
                                    "The PDF remains saved in your workspace. "
                                    "It can be indexed again after resolving "
                                    "the issue."
                                )

                        invalidate_document_cache()

                        invalidate_activity_cache()

                    for message in skipped:
                        st.warning(message)

                    if not saved and not skipped:
                        st.info("No files were saved.")

    st.write("")

    render_section_header(
        title="Available documents",
        description="PDF files currently stored in your workspace.",
    )

    document_paths = get_document_paths()

    if not document_paths:

        render_empty_state(
            title="Your knowledge base is empty",
            description=(
                "Upload your first PDF document to start "
                "building your local knowledge base."
            ),
            icon="📂",
        )

        return

    st.caption(
        f"{len(document_paths)} PDF document(s) available."
    )

    for document_path in document_paths:

        is_demo_document = (
            document_path.parent == SAMPLE_PDF_DIR
        )

        file_size = document_path.stat().st_size / 1024

        with st.container(border=True):

            file_column, size_column, status_column = st.columns(
                [3, 1, 1.4],
                vertical_alignment="center",
            )

            with file_column:

                st.markdown(
                    f"**📄 {document_path.name}**"
                )

                st.caption(
                    str(document_path.relative_to(ROOT_DIR))
                )

            with size_column:

                st.caption(
                    f"{file_size:,.1f} KB"
                )

            with status_column:

                try:

                    indexed_chunks = (
                        get_vector_store().count_by_source(
                            document_path.name
                        )
                    )

                    if indexed_chunks > 0:

                        render_badge(
                            "Indexed",
                            variant="success",
                        )

                        st.caption(
                            f"{indexed_chunks} chunks"
                        )

                    elif is_demo_document:

                        render_badge(
                            "Not indexed",
                            variant="warning",
                        )

                    else:

                        render_badge(
                            "Stored",
                            variant="warning",
                        )

                except Exception:

                    render_badge(
                        "Status unavailable",
                        variant="warning",
                    )


# =========================================================
# AI ASSISTANT
# =========================================================

def render_ai_assistant() -> None:
    """Render the interactive document question-and-answer interface."""

    render_section_header(
        title="AI Assistant",
        description=(
            "Ask questions about your indexed documents and receive "
            "answers with verified source references."
        ),
        eyebrow="LOCAL DOCUMENT INTELLIGENCE",
    )

    toolbar_column, action_column = st.columns(
        [3, 1],
        vertical_alignment="center",
    )

    with toolbar_column:

        render_badge(
            "Local AI · Qwen 3",
            variant="success",
        )

    with action_column:

        if st.button(
            "＋ New conversation",
            use_container_width=True,
            key="clear_conversation",
        ):

            st.session_state.chat_history = []

            invalidate_activity_cache()

            st.toast(
                "Conversation cleared.",
                icon="✨",
            )

            st.rerun()

    st.divider()

    history = st.session_state.chat_history

    if not history:

        render_empty_state(
            title="Start a conversation with NEXORA",
            description=(
                "Ask a question about the documents in your indexed "
                "knowledge base. NEXORA will retrieve supporting "
                "passages and generate a grounded answer."
            ),
            icon="✦",
        )

        st.write("")
        st.markdown("**Try asking:**")

        suggestion_columns = st.columns(3)

        suggestions = [
            "What is the leave policy?",
            "Explain the employee onboarding process.",
            "Summarize the IT security policy.",
        ]

        for column, suggestion in zip(
            suggestion_columns,
            suggestions,
        ):

            with column:

                if st.button(
                    suggestion,
                    use_container_width=True,
                    key=f"suggestion_{suggestion}",
                ):

                    st.session_state.pending_question = suggestion
                    st.rerun()

    for message in history:

        role = message["role"]

        render_chat_message(
            role=role,
            content=message["content"],
        )

        if role == "assistant":

            citations = message.get("citations", [])

            if citations:

                with st.expander(
                    f"View {len(citations)} source citation(s)"
                ):

                    render_source_citations(citations)

            if message.get("status") == "fallback":

                st.info(
                    "This response is a document-coverage fallback."
                )

            if message.get("error"):

                st.error(message["error"])

    question = st.chat_input(
        "Ask anything about your documents...",
        key="chat_prompt",
    )

    pending_question = st.session_state.pop(
        "pending_question",
        None,
    )

    if pending_question:
        question = pending_question

    if not question or not question.strip():
        return

    clean_question = question.strip()

    st.session_state.chat_history.append({
        "role": "user",
        "content": clean_question,
        "timestamp": datetime.now().isoformat(),
    })

    invalidate_activity_cache()

    try:

        with st.spinner(
            "NEXORA is searching your documents and preparing an answer..."
        ):

            pipeline = get_rag_pipeline()

            result = pipeline.ask(
                question=clean_question,
                top_k=DEFAULT_TOP_K,
            )

        assistant_message = {
            "role": "assistant",
            "content": result["answer"],
            "citations": result.get("citations", []),
            "sources": result.get("sources", []),
            "status": result.get("status", "answered"),
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as error:

        assistant_message = {
            "role": "assistant",
            "content": (
                "NEXORA could not complete the request. "
                "Please check the local AI server and try again."
            ),
            "citations": [],
            "sources": [],
            "status": "error",
            "error": str(error),
            "timestamp": datetime.now().isoformat(),
        }

    st.session_state.chat_history.append(assistant_message)

    st.rerun()


# =========================================================
# SETTINGS AND SERVICE STATUS
# =========================================================

def render_settings() -> None:
    """Display local AI configuration and service health."""

    render_section_header(
        title="Settings",
        description=(
            "Review NEXORA's local runtime configuration "
            "and service health."
        ),
        eyebrow="WORKSPACE CONFIGURATION",
    )

    model_name = os.getenv(
        "LLM_MODEL",
        "Not configured",
    )

    server_url = os.getenv(
        "LM_STUDIO_BASE_URL",
        "http://127.0.0.1:1234/v1",
    )

    with st.container(border=True):

        st.markdown(
            """
            <div class="nx-icon-orb">⌘</div>
            <h3>Local language model</h3>
            <p>
                Language generation is handled through your
                locally hosted LM Studio server.
            </p>
            """,
            unsafe_allow_html=True,
        )

        col_one, col_two = st.columns(2)

        with col_one:

            st.text_input(
                "Model identifier",
                value=model_name,
                disabled=True,
                key="settings_model_name",
            )

        with col_two:

            st.text_input(
                "Local server endpoint",
                value=server_url,
                disabled=True,
                key="settings_server_url",
            )

    st.write("")

    with st.container(border=True):

        st.markdown(
            """
            <div class="nx-icon-orb">◉</div>
            <h3>Service health</h3>
            <p>
                Check connectivity to the local Qwen model
                and persistent ChromaDB database.
            </p>
            """,
            unsafe_allow_html=True,
        )

        if st.button(
            "Check connections",
            type="primary",
            use_container_width=True,
            key="check_services",
        ):

            with st.spinner("Checking local services..."):

                try:

                    llm_connected = get_llm_client().test_connection()
                    database_count = get_vector_store().count()

                    if llm_connected:

                        st.success(
                            "LM Studio connection successful."
                        )

                    st.success(
                        f"ChromaDB connection successful. "
                        f"{database_count:,} chunks indexed."
                    )

                    st.toast(
                        "Service checks completed.",
                        icon="✅",
                    )

                except Exception as error:

                    st.error(
                        f"Service check failed: {error}"
                    )


# =========================================================
# APPLICATION ROUTER
# =========================================================

def main() -> None:
    """Initialize the application and route to the selected page."""

    initialize_session_state()

    active_page = render_sidebar()

    if active_page == "Overview":

        render_overview()

    elif active_page == "Knowledge Base":

        render_knowledge_base()

    elif active_page == "AI Assistant":

        render_ai_assistant()

    elif active_page == "Settings":

        render_settings()

    else:

        render_overview()


if __name__ == "__main__":
    main()
