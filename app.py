from __future__ import annotations

import html
import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from modules.document_processor import process_uploads
from modules.entity_extractor import extract_entities
from modules.relationship_builder import build_relationships
from modules.graph_analyzer import graph_metrics, build_graph_figure, find_entity_contexts

st.set_page_config(
    page_title="LinkSphere | Knowledge Discovery",
    page_icon="◎",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --ink-dark: #131b36;
    --ink-body: #232e4d;
    --ink-muted: #4a5778;
    --glass-bg: rgba(255, 255, 255, 0.72);
    --glass-strong: rgba(255, 255, 255, 0.88);
    --glass-border: rgba(255, 255, 255, 0.95);
    --royal-blue: #4666e5;
    --sky-blue: #3b9ae8;
    --violet: #7c5dfa;
    --magenta: #d45da8;
    --emerald: #0d8a60;
}

/* Pastel Aurora Glassmorphism Background */
.stApp {
    background:
        radial-gradient(circle at 12% 10%, rgba(186, 214, 255, 0.88) 0%, transparent 42%),
        radial-gradient(circle at 86% 14%, rgba(219, 204, 255, 0.88) 0%, transparent 45%),
        radial-gradient(circle at 75% 78%, rgba(246, 212, 238, 0.78) 0%, transparent 45%),
        radial-gradient(circle at 20% 85%, rgba(196, 229, 255, 0.88) 0%, transparent 48%),
        linear-gradient(135deg, #e7efff 0%, #eef0ff 50%, #f5ecff 100%);
    color: var(--ink-dark);
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* Frosted Glass Sidebar */
[data-testid="stSidebar"] {
    background: rgba(255, 255, 255, 0.65) !important;
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border-right: 1px solid var(--glass-border);
}

[data-testid="stSidebar"] * {
    color: var(--ink-dark) !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1480px;
}

/* Dark High-Contrast Typography */
h1, h2, h3, h4 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: var(--ink-dark) !important;
    letter-spacing: -0.025em;
}

h1 { font-size: 2.2rem !important; font-weight: 800 !important; }
h2 { font-size: 1.35rem !important; font-weight: 700 !important; }
h3 { font-size: 1.05rem !important; font-weight: 700 !important; }

p, label, span, div, .stMarkdown, .stCaption {
    color: var(--ink-body);
}

/* Hero Glass Banner */
.hero {
    padding: 26px 30px;
    background: var(--glass-bg);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1.5px solid var(--glass-border);
    border-radius: 22px;
    box-shadow: 0 12px 32px rgba(70, 95, 165, 0.08);
    margin-bottom: 22px;
}

.eyebrow {
    color: var(--royal-blue);
    text-transform: uppercase;
    letter-spacing: 0.14em;
    font-size: 0.72rem;
    font-weight: 700;
}

.hero-title {
    font-size: 2.15rem;
    font-weight: 800;
    color: var(--ink-dark);
    margin: 4px 0 6px 0;
    line-height: 1.18;
}

.hero-sub {
    color: var(--ink-muted);
    max-width: 780px;
    font-size: 0.96rem;
    line-height: 1.55;
}

/* Reference-Style Glass Metric Cards */
.metric-card {
    background: var(--glass-bg);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1.5px solid var(--glass-border);
    border-radius: 20px;
    padding: 18px 20px;
    min-height: 145px;
    box-shadow: 0 10px 26px rgba(70, 95, 165, 0.07);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.metric-card:hover {
    transform: translateY(-2px);
    background: var(--glass-strong);
    box-shadow: 0 14px 32px rgba(70, 95, 165, 0.12);
}

.metric-icon {
    width: 38px;
    height: 38px;
    border-radius: 11px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 1.05rem;
    font-weight: 700;
    margin-bottom: 12px;
}

.icon-indigo { background: rgba(70, 102, 229, 0.16); color: #3552d4; }
.icon-sky    { background: rgba(59, 154, 232, 0.16); color: #1d75c2; }
.icon-violet { background: rgba(124, 93, 250, 0.16); color: #5f3ee6; }
.icon-rose   { background: rgba(212, 93, 168, 0.16); color: #b53887; }

.metric-label {
    color: var(--ink-muted);
    font-size: 0.82rem;
    font-weight: 700;
}

.metric-value {
    font-size: 1.9rem;
    font-weight: 800;
    color: var(--ink-dark);
    line-height: 1.15;
    margin: 4px 0;
}

.metric-note {
    color: var(--emerald);
    font-size: 0.76rem;
    font-weight: 700;
}

/* Standard Glass Panels */
.panel {
    background: var(--glass-bg);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1.5px solid var(--glass-border);
    border-radius: 18px;
    padding: 18px 20px;
    box-shadow: 0 8px 24px rgba(70, 95, 165, 0.06);
}

.pill {
    display: inline-block;
    padding: 4px 11px;
    border-radius: 30px;
    background: rgba(70, 102, 229, 0.14);
    border: 1px solid rgba(70, 102, 229, 0.28);
    color: #2f4cc7 !important;
    font-size: 0.70rem;
    font-weight: 700;
    letter-spacing: 0.06em;
}

.small-muted {
    color: var(--ink-muted);
    font-size: 0.82rem;
    font-weight: 500;
}

/* Sidebar Radio Navigation Pill */
div[role="radiogroup"] > label {
    padding: 8px 12px !important;
    border-radius: 12px !important;
    margin-bottom: 4px !important;
    transition: background 0.2s ease;
}

div[role="radiogroup"] > label:hover {
    background: rgba(70, 102, 229, 0.08);
}

div[role="radiogroup"] > label[data-checked="true"] {
    background: rgba(70, 102, 229, 0.16) !important;
    border: 1px solid rgba(70, 102, 229, 0.30);
}

div[role="radiogroup"] > label[data-checked="true"] p {
    color: #2f4cc7 !important;
    font-weight: 700 !important;
}

/* Sidebar Highlight Card */
.sidebar-highlight {
    background: linear-gradient(135deg, #5b7cfa 0%, #8668f7 100%);
    border-radius: 16px;
    padding: 16px;
    box-shadow: 0 10px 22px rgba(91, 124, 250, 0.28);
    margin-top: 12px;
}

.sidebar-highlight-title {
    color: #ffffff !important;
    font-weight: 700;
    font-size: 0.92rem;
    margin-bottom: 4px;
}

.sidebar-highlight-text {
    color: rgba(255, 255, 255, 0.95) !important;
    font-size: 0.78rem;
    line-height: 1.45;
}

/* Expander, File Uploader & Form Controls */
div[data-testid="stExpander"] {
    background: var(--glass-bg);
    backdrop-filter: blur(18px);
    border: 1.5px solid var(--glass-border);
    border-radius: 18px;
}

div[data-testid="stFileUploader"] {
    background: rgba(255, 255, 255, 0.80);
    border: 1.5px dashed rgba(70, 102, 229, 0.38);
    border-radius: 15px;
    padding: 10px;
}

input[type="text"], div[data-baseweb="select"] > div {
    background-color: rgba(255, 255, 255, 0.92) !important;
    color: var(--ink-dark) !important;
    border-color: rgba(70, 102, 229, 0.28) !important;
    border-radius: 12px !important;
}

/* Primary Buttons */
.stButton > button, .stDownloadButton > button {
    border-radius: 12px;
    border: none;
    background: linear-gradient(110deg, #4b6ef5 0%, #7a5df8 100%);
    color: #ffffff !important;
    font-weight: 700;
    min-height: 2.65rem;
    box-shadow: 0 8px 20px rgba(75, 110, 245, 0.25);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 10px 24px rgba(75, 110, 245, 0.35);
    color: #ffffff !important;
}

.stButton > button p, .stDownloadButton > button p {
    color: #ffffff !important;
}

.stButton > button:disabled {
    background: rgba(160, 174, 208, 0.45) !important;
    color: #5c6885 !important;
    box-shadow: none;
}

/* Plotly Chart Container & DataFrames */
[data-testid="stPlotlyChart"] {
    background: var(--glass-strong);
    border-radius: 18px;
    padding: 10px;
    border: 1.5px solid var(--glass-border);
    box-shadow: 0 8px 24px rgba(70, 95, 165, 0.06);
    overflow: hidden;
}

[data-testid="stDataFrame"] {
    background: var(--glass-strong);
    border-radius: 16px;
    padding: 0px;
    border: 1.5px solid var(--glass-border);
    box-shadow: 0 8px 24px rgba(70, 95, 165, 0.06);
    overflow: hidden;
}

[data-testid="stDataFrame"] > div {
    border-radius: 16px !important;
}

/* Footer */
.footer-glass {
    background: var(--glass-bg);
    backdrop-filter: blur(16px);
    border: 1px solid var(--glass-border);
    border-radius: 16px;
    padding: 14px 20px;
    text-align: center;
    color: var(--ink-muted);
    font-size: 0.78rem;
    font-weight: 600;
    margin-top: 24px;
}

hr { border-color: rgba(70, 102, 229, 0.16); }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

if "workspace" not in st.session_state:
    st.session_state.workspace = None
if "active_entity" not in st.session_state:
    st.session_state.active_entity = None


def style_graph_for_light_glass(fig):
    """Force dark readable node labels, crisp node borders, and visible edge lines on light glass."""
    fig.update_layout(
        paper_bgcolor="rgba(255, 255, 255, 0.0)",
        plot_bgcolor="rgba(255, 255, 255, 0.0)",
        font=dict(color="#131b36", family="Plus Jakarta Sans, sans-serif", size=12),
        legend=dict(
            font=dict(color="#131b36", size=12),
            bgcolor="rgba(255, 255, 255, 0.75)",
            bordercolor="rgba(70, 102, 229, 0.2)",
            borderwidth=1,
        ),
        hoverlabel=dict(
            bgcolor="#ffffff",
            bordercolor="#4666e5",
            font=dict(color="#131b36", size=13),
        ),
    )
    for trace in fig.data:
        mode = getattr(trace, "mode", "") or ""
        if "lines" in mode and "markers" not in mode:
            trace.line.color = "rgba(70, 102, 229, 0.35)"
            if not trace.line.width or trace.line.width < 1.2:
                trace.line.width = 1.4
        if "markers" in mode:
            trace.marker.line = dict(color="#ffffff", width=1.8)
            trace.marker.opacity = 0.95
        if "text" in mode:
            trace.textfont = dict(
                color="#131b36",
                size=12,
                family="Plus Jakarta Sans, sans-serif",
            )
    return fig


def metric_card(label: str, value, note: str = "", icon: str = "◈", variant: str = "indigo"):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-icon icon-{variant}">{icon}</div>
            <div class="metric-label">{html.escape(str(label))}</div>
            <div class="metric-value">{html.escape(str(value))}</div>
            <div class="metric-note">{html.escape(str(note))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def make_csv(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8-sig")


# --- Sidebar ---
st.sidebar.markdown("## ◎ LinkSphere")
st.sidebar.markdown('<span class="pill">KNOWLEDGE INTELLIGENCE</span>', unsafe_allow_html=True)
st.sidebar.markdown("")

page = st.sidebar.radio(
    "WORKSPACE",
    ["Overview", "Knowledge Graph", "Entity Explorer", "Document Insights"],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Analysis Settings**")
min_frequency = st.sidebar.slider("Minimum entity frequency", 1, 10, 1)
max_nodes = st.sidebar.slider("Maximum graph nodes", 10, 100, 55, 5)

st.sidebar.markdown(
    """
    <div class="sidebar-highlight">
        <div class="sidebar-highlight-title">Graph Tip</div>
        <div class="sidebar-highlight-text">
            Relationships are inferred from entity co-occurrence in the same text segment.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Hero Header ---
st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">AI-Powered Document Intelligence</div>
        <div class="hero-title">LinkSphere Dashboard</div>
        <div class="hero-sub">
            Transform unstructured text into an explorable knowledge network. Extract named entities, trace where they appear, and uncover cross-document connections.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Document Uploader ---
with st.expander("＋ Add documents to your workspace", expanded=st.session_state.workspace is None):
    st.write("Upload multiple PDF or TXT files, or load the included sample dataset to explore LinkSphere immediately.")
    uploaded = st.file_uploader(
        "Choose documents",
        type=["pdf", "txt"],
        accept_multiple_files=True,
        help="PDFs are processed as text-based PDFs. Scanned image-only PDFs may require OCR.",
    )
    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("Analyze uploaded documents", use_container_width=True, disabled=not uploaded):
            with st.spinner("Extracting text, identifying entities, and building the knowledge network..."):
                docs, warnings = process_uploads(uploaded)
                if not docs:
                    st.error("No readable text was found. Check the uploaded files and try again.")
                else:
                    entity_data = extract_entities(docs)
                    rel_data = build_relationships(docs, entity_data)
                    st.session_state.workspace = {
                        "documents": docs,
                        "entities": entity_data,
                        "relationships": rel_data,
                        "warnings": warnings,
                    }
                    st.session_state.active_entity = None
                    st.success(f"Analysis complete: {len(docs)} documents processed.")
                    st.rerun()
    with c2:
        if st.button("Load demo workspace", use_container_width=True):
            demo_dir = Path(__file__).parent / "data" / "sample_documents"
            demo_files = [
                type("DemoUpload", (), {"name": p.name, "getvalue": lambda self, p=p: p.read_bytes()})()
                for p in sorted(demo_dir.glob("*.txt"))
            ]
            docs, warnings = process_uploads(demo_files)
            entity_data = extract_entities(docs)
            rel_data = build_relationships(docs, entity_data)
            st.session_state.workspace = {
                "documents": docs,
                "entities": entity_data,
                "relationships": rel_data,
                "warnings": warnings,
            }
            st.session_state.active_entity = None
            st.rerun()

workspace = st.session_state.workspace

if workspace:
    docs = workspace["documents"]
    entities = workspace["entities"]
    relationships = workspace["relationships"]
    entity_df = pd.DataFrame(entities)
    rel_df = pd.DataFrame(relationships)

    visible_entities = [e for e in entities if e["frequency"] >= min_frequency]
    visible_entities = sorted(visible_entities, key=lambda x: x["frequency"], reverse=True)[:max_nodes]
    visible_names = {e["entity"] for e in visible_entities}
    visible_rels = [r for r in relationships if r["source"] in visible_names and r["target"] in visible_names]
    metrics = graph_metrics(visible_entities, visible_rels, docs)

    if workspace["warnings"]:
        with st.expander(f"Processing notes ({len(workspace['warnings'])})"):
            for warning in workspace["warnings"]:
                st.warning(warning)

    if page == "Overview":
        cols = st.columns(4)
        with cols[0]:
            metric_card("Documents", len(docs), "↑ Files analyzed", icon="📄", variant="indigo")
        with cols[1]:
            metric_card("Unique Entities", len(entities), "↑ Named entities detected", icon="◈", variant="sky")
        with cols[2]:
            metric_card("Connections", len(relationships), "↑ Co-occurrence links", icon="☍", variant="violet")
        with cols[3]:
            metric_card("Entity Categories", len(set(e["label"] for e in entities)), "↑ NER types active", icon="❖", variant="rose")

        st.markdown("")
        left, right = st.columns([1.45, 1])
        with left:
            st.markdown("### Knowledge Network Preview")
            fig = build_graph_figure(visible_entities, visible_rels, height=430)
            fig = style_graph_for_light_glass(fig)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": True, "scrollZoom": True})

        with right:
            st.markdown("### Most Frequent Entities")
            if entities:
                top = pd.DataFrame(sorted(entities, key=lambda x: x["frequency"], reverse=True)[:10])
                st.dataframe(
                    top[["entity", "label", "frequency", "document_count"]],
                    hide_index=True,
                    use_container_width=True,
                    height=410,
                )
            else:
                st.info("No entities were found in these documents.")

        st.markdown("### Document Collection")
        doc_cols = st.columns(3)
        for idx, doc in enumerate(docs):
            safe_name = html.escape(doc["name"])
            with doc_cols[idx % 3]:
                st.markdown(
                    f"""
                    <div class="panel" style="padding:14px 16px;margin-bottom:12px;">
                        <div style="font-weight:700;color:#131b36;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;" title="{safe_name}">{safe_name}</div>
                        <div class="small-muted" style="margin-top:4px;">{doc["word_count"]:,} words · {doc["paragraph_count"]} text segments</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("### Quick Exports")
        a, b, c = st.columns(3)
        with a:
            st.download_button(
                "Download entities CSV",
                make_csv(entity_df),
                "linksphere_entities.csv",
                "text/csv",
                use_container_width=True,
                disabled=entity_df.empty,
            )
        with b:
            st.download_button(
                "Download relationships CSV",
                make_csv(rel_df),
                "linksphere_relationships.csv",
                "text/csv",
                use_container_width=True,
                disabled=rel_df.empty,
            )
        with c:
            payload = {
                "documents": [{"name": d["name"], "word_count": d["word_count"]} for d in docs],
                "entities": entities,
                "relationships": relationships,
            }
            st.download_button(
                "Download analysis JSON",
                json.dumps(payload, indent=2),
                "linksphere_analysis.json",
                "application/json",
                use_container_width=True,
            )

    elif page == "Knowledge Graph":
        st.subheader("Explore the Knowledge Network")
        st.caption(
            "Each node represents an entity. A link represents co-occurrence in at least one paragraph. Larger nodes appear more frequently."
        )
        if not visible_entities:
            st.info("No entities match the current filters. Lower the minimum frequency.")
        else:
            fig = build_graph_figure(visible_entities, visible_rels, height=650)
            fig = style_graph_for_light_glass(fig)
            st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True, "displaylogo": False})
            st.markdown("### Strongest Observed Connections")
            if visible_rels:
                strongest = pd.DataFrame(sorted(visible_rels, key=lambda r: r["weight"], reverse=True)[:15])
                st.dataframe(
                    strongest.rename(
                        columns={
                            "source": "Entity A",
                            "target": "Entity B",
                            "weight": "Shared segments",
                            "documents": "Shared documents",
                        }
                    )[["Entity A", "Entity B", "Shared segments", "Shared documents"]],
                    hide_index=True,
                    use_container_width=True,
                )
            else:
                st.info("No entity pairs co-occur in the same paragraph.")

    elif page == "Entity Explorer":
        st.subheader("Entity Explorer")
        if entities:
            entity_names = sorted([e["entity"] for e in entities], key=str.casefold)
            chosen = st.selectbox(
                "Select an entity",
                entity_names,
                index=entity_names.index(st.session_state.active_entity)
                if st.session_state.active_entity in entity_names
                else 0,
            )
            st.session_state.active_entity = chosen
            item = next(e for e in entities if e["entity"] == chosen)

            a, b, c = st.columns(3)
            with a:
                metric_card("Mentions", item["frequency"], "Across all documents", icon="◈", variant="indigo")
            with b:
                metric_card("Documents", item["document_count"], "Documents containing entity", icon="📄", variant="sky")
            with c:
                metric_card("Category", item["label"], "Detected entity type", icon="❖", variant="violet")

            st.markdown("### Where It Appears")
            for context in find_entity_contexts(chosen, docs):
                safe_doc = html.escape(context["document"])
                safe_txt = html.escape(context["text"])
                st.markdown(
                    f"""
                    <div class="panel" style="margin-bottom:10px;">
                        <div class="eyebrow">{safe_doc}</div>
                        <div style="margin-top:7px;line-height:1.65;color:#131b36;">{safe_txt}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            st.markdown("### Connected Entities")
            connected = []
            for rel in relationships:
                if rel["source"] == chosen:
                    connected.append(
                        {
                            "Entity": rel["target"],
                            "Shared segments": rel["weight"],
                            "Shared documents": ", ".join(rel["documents"]),
                        }
                    )
                elif rel["target"] == chosen:
                    connected.append(
                        {
                            "Entity": rel["source"],
                            "Shared segments": rel["weight"],
                            "Shared documents": ", ".join(rel["documents"]),
                        }
                    )
            if connected:
                st.dataframe(
                    pd.DataFrame(sorted(connected, key=lambda x: x["Shared segments"], reverse=True)),
                    hide_index=True,
                    use_container_width=True,
                )
            else:
                st.info("No co-occurrence connections were found for this entity.")
        else:
            st.info("No named entities were extracted. Try the demo workspace or upload text-rich documents.")

    elif page == "Document Insights":
        st.subheader("Cross-Document Intelligence")
        query = st.text_input(
            "Search extracted entities or document text",
            placeholder="e.g. renewable energy, Acme Corporation...",
        )
        if query:
            matches = [e for e in entities if query.casefold() in e["entity"].casefold()]
            if matches:
                st.markdown("**Matching entities**")
                st.dataframe(
                    pd.DataFrame(matches)[["entity", "label", "frequency", "document_count"]],
                    hide_index=True,
                    use_container_width=True,
                )
            contexts = []
            for d in docs:
                for i, para in enumerate(d["paragraphs"]):
                    if query.casefold() in para.casefold():
                        contexts.append({"Document": d["name"], "Segment": i + 1, "Matching text": para})
            if contexts:
                st.markdown("**Matching text segments**")
                st.dataframe(pd.DataFrame(contexts), hide_index=True, use_container_width=True)
            if not matches and not contexts:
                st.info("No matches found.")

        st.markdown("### Entity Distribution by Document")
        rows = []
        for doc in docs:
            for ent in entities:
                if doc["name"] in ent["documents"]:
                    rows.append(
                        {
                            "Document": doc["name"],
                            "Entity": ent["entity"],
                            "Category": ent["label"],
                            "Mentions": ent["document_counts"].get(doc["name"], 0),
                        }
                    )
        if rows:
            dist = pd.DataFrame(rows)
            chart = dist.groupby("Document", as_index=False)["Entity"].count().rename(
                columns={"Entity": "Unique entities"}
            )
            bar_fig = go.Figure(
                go.Bar(
                    x=chart["Document"],
                    y=chart["Unique entities"],
                    marker=dict(
                        color="#4666e5",
                        line=dict(color="#3552d4", width=1),
                    ),
                    text=chart["Unique entities"],
                    textposition="outside",
                    textfont=dict(color="#131b36", size=12),
                )
            )
            bar_fig.update_layout(
                height=340,
                margin=dict(l=30, r=20, t=30, b=40),
                paper_bgcolor="rgba(255, 255, 255, 0.0)",
                plot_bgcolor="rgba(255, 255, 255, 0.0)",
                font=dict(color="#131b36", family="Plus Jakarta Sans, sans-serif"),
                xaxis=dict(
                    title="Document",
                    tickangle=0,
                    tickfont=dict(color="#131b36", size=12),
                    title_font=dict(color="#131b36", size=13),
                    showgrid=False,
                ),
                yaxis=dict(
                    title="Unique entities",
                    tickfont=dict(color="#131b36", size=12),
                    title_font=dict(color="#131b36", size=13),
                    gridcolor="rgba(70, 102, 229, 0.14)",
                    zerolinecolor="rgba(70, 102, 229, 0.25)",
                ),
            )
            st.plotly_chart(bar_fig, use_container_width=True, config={"displayModeBar": False})
            st.dataframe(dist, hide_index=True, use_container_width=True)
        else:
            st.info("No document-level entity statistics available.")

else:
    st.markdown("## Your Workspace Is Ready")
    st.markdown("Upload your own documents above, or load the demo workspace to see the full experience.")
    cols = st.columns(3)
    with cols[0]:
        metric_card("Step 01", "Extract", "Identify named entities", icon="📄", variant="indigo")
    with cols[1]:
        metric_card("Step 02", "Connect", "Discover co-occurrence links", icon="☍", variant="sky")
    with cols[2]:
        metric_card("Step 03", "Explore", "Navigate the knowledge graph", icon="❖", variant="violet")

    st.markdown("### What You Can Investigate")
    x, y, z = st.columns(3)
    with x:
        st.markdown(
            '<div class="panel"><div class="eyebrow">ENTITY DISCOVERY</div><h3>Who and what appears?</h3><p class="small-muted">Find people, organizations, locations, dates, and other named concepts across your files.</p></div>',
            unsafe_allow_html=True,
        )
    with y:
        st.markdown(
            '<div class="panel"><div class="eyebrow">RELATIONSHIP MAPPING</div><h3>What appears together?</h3><p class="small-muted">Build weighted links from entities mentioned in the same text segment.</p></div>',
            unsafe_allow_html=True,
        )
    with z:
        st.markdown(
            '<div class="panel"><div class="eyebrow">CROSS-DOCUMENT SEARCH</div><h3>Where is it mentioned?</h3><p class="small-muted">Trace entity mentions and compare information across a document collection.</p></div>',
            unsafe_allow_html=True,
        )

st.markdown(
    '<div class="footer-glass">LINKSPHERE · DOCUMENT INTELLIGENCE WORKSPACE · Built with Python, spaCy, NetworkX and Plotly</div>',
    unsafe_allow_html=True,
)