# LinkSphere – AI Knowledge Discovery Engine

LinkSphere is a Python-based document intelligence application that extracts named entities from multiple PDF and TXT documents, discovers co-occurrence relationships, and visualizes them as an interactive knowledge graph.

## Features

- Multi-file PDF and TXT upload
- Text extraction with PyMuPDF
- Named Entity Recognition (NER) with spaCy
- Entity normalization and frequency aggregation
- Weighted co-occurrence relationship discovery
- Interactive graph visualization with Plotly and NetworkX
- Entity explorer with source-document context
- Cross-document search and document-level insights
- CSV exports for entities and relationships
- JSON export of the complete analysis
- Included sample workspace for an immediate demonstration

## Technology stack

Python, Streamlit, spaCy, NetworkX, Plotly, Pandas, PyMuPDF.

## Requirements

- Python 3.10–3.13 (use a Python version supported by the installed spaCy release)
- Internet access for the initial spaCy model download
- VS Code (recommended)

## Setup on Windows

Open the project folder in VS Code. In the integrated terminal:

```powershell
py -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Run the application:

```powershell
python -m streamlit run app.py
```

Open the local URL printed in the terminal (normally http://localhost:8501).

## Quick demo

1. Open LinkSphere in your browser.
2. Expand **Add documents to your workspace**.
3. Select **Load demo workspace**.
4. Explore Overview, Knowledge Graph, Entity Explorer, and Document Insights.

## Run tests

```powershell
python -m pytest -q
```

## How relationship discovery works

The application uses a co-occurrence approach. When two recognized entities appear in the same text segment (paragraph), LinkSphere records one shared-segment observation for that pair. Repeated observations increase the edge weight. This is a lightweight and explainable baseline for discovering contextual associations.

**Important:** Co-occurrence does not prove that two entities have a direct, factual, causal, or organizational relationship. The graph should be interpreted as a discovery aid, and important findings should be verified against the original document context.

## Limitations

- The bundled spaCy model is intended for English-language text.
- Text-based PDFs are supported. Scanned/image-only PDFs do not contain extractable text and need an OCR extension.
- NER quality depends on document quality and the pretrained model.
- Entity aliases (for example, abbreviations and full legal names) are not automatically resolved in this version.
- The application runs locally and does not upload documents to a hosted service.

## Project structure

```text
LinkSphere/
├── app.py
├── requirements.txt
├── README.md
├── modules/
│   ├── __init__.py
│   ├── document_processor.py
│   ├── entity_extractor.py
│   ├── relationship_builder.py
│   └── graph_analyzer.py
├── data/
│   └── sample_documents/
└── tests/
    ├── test_extraction.py
    └── test_relationships.py
```

## Future improvements

- OCR support for scanned PDFs
- Sentence-level relation extraction
- Entity alias resolution and coreference resolution
- Persistent workspaces and database storage
- Knowledge graph export to GraphML
- User-defined entity and relationship types

## Author

Built as an educational AI/NLP and graph analytics project.
