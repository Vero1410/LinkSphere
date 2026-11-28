# 🔍 LinkSphere – AI Knowledge Discovery Engine

**Discover hidden connections across documents using Natural Language Processing and Knowledge Graphs.**

LinkSphere is an AI-powered document intelligence application that extracts meaningful information from multiple PDF and TXT documents, identifies named entities, and discovers contextual relationships between them.

It transforms unstructured text into an interactive knowledge network, helping users explore entities, understand their connections, and uncover information distributed across multiple documents.

---

## 🚀 Project Overview

When working with multiple documents, finding connections between people, organizations, locations, and other important entities can be time-consuming.

LinkSphere addresses this problem through Natural Language Processing (NLP) and graph-based analysis.

Users can upload multiple documents or explore the built-in demo workspace. The system extracts named entities, analyzes their occurrences, identifies co-occurrence relationships, and presents the results through an interactive dashboard.

## ✨ Key Features

### 1. Multi-Document Processing
- Upload multiple PDF and TXT documents.
- Extract and process document text.
- Analyze information across multiple documents.
- Explore a built-in sample dataset.

### 2. AI-Powered Entity Extraction
- Extract named entities using spaCy NLP.
- Identify people, organizations, locations, dates, and other supported entity types.
- Calculate entity frequency.
- Track the documents in which entities appear.

### 3. Interactive Knowledge Graph
- Visualize relationships between extracted entities.
- Discover connections based on entity co-occurrence.
- Explore graph nodes and connections interactively.
- Filter the graph based on analysis settings.

### 4. Entity Explorer
- Browse extracted entities.
- Examine entity frequency and document distribution.
- Explore the context in which entities appear.
- Investigate connections between entities.

### 5. Document Insights
- Analyze entity distribution across documents.
- Compare document-level entity occurrences.
- Search for information across the document collection.
- Explore cross-document insights.

### 6. Data Export
- Export extracted entity information as CSV.
- Export analysis results as JSON.

---

## 🧠 How It Works

LinkSphere follows a document-to-knowledge discovery pipeline.

```text
       PDF / TXT Documents
                |
                v
       Document Processing
                |
                v
        Text Extraction
                |
                v
       NLP Entity Extraction
                |
                v
       Entity Identification
                |
                v
     Co-occurrence Analysis
                |
                v
       Knowledge Graph
                |
                v
       Interactive Dashboard
                |
                v
       Insights & Data Export
```

### Core Methodology

**1. Document Processing**

Uploaded documents are processed to extract their textual content.

**2. Named Entity Recognition (NER)**

spaCy identifies named entities such as people, organizations, locations, and dates.

**3. Entity Analysis**

Extracted entities are normalized and analyzed to calculate their frequencies and document occurrences.

**4. Relationship Discovery**

The system identifies pairs of entities appearing within the same paragraph. These co-occurrences are used to construct weighted relationships.

**5. Knowledge Graph Generation**

NetworkX represents entities as graph nodes and their co-occurrences as weighted edges.

**6. Interactive Visualization**

Plotly visualizes the resulting knowledge network, allowing users to explore connections and document insights.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| spaCy | Natural Language Processing and NER |
| NetworkX | Knowledge graph construction and analysis |
| Plotly | Interactive graph visualization |
| Pandas | Data processing and analysis |
| PyMuPDF | PDF text extraction |
| Pytest | Testing |

---

## 📁 Project Structure

```text
LinkSphere/
│
├── app.py
│
├── modules/
│   ├── __init__.py
│   ├── document_processor.py
│   ├── entity_extractor.py
│   ├── relationship_builder.py
│   └── graph_analyzer.py
│
├── data/
│   └── sample_documents/
│       ├── 01_research.txt
│       ├── 02_partnerships.txt
│       └── 03_news.txt
│
├── tests/
│   ├── test_extraction.py
│   └── test_relationships.py
│
├── requirements.txt
├── README.md
├── run_windows.bat
└── .gitignore
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or later (use a version compatible with the installed dependencies).
- pip package manager.
- Git.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Vero1410/LinkSphere.git
```

### Step 2: Navigate to the Project Directory

```bash
cd LinkSphere
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 6: Download the spaCy Language Model

```bash
python -m spacy download en_core_web_sm
```

### Step 7: Run the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

---

## 🧪 Running Tests

Run the project's test suite using:

```bash
python -m pytest
```

---

## 📊 Applications

LinkSphere can be useful for:

- Research paper analysis.
- Academic document exploration.
- News and article analysis.
- Organizational information discovery.
- Connecting information across multiple reports.
- Exploring relationships within collections of text documents.

---

## ⚠️ Limitations

- The current entity extraction pipeline uses spaCy's English small language model.
- Scanned PDFs containing images may require OCR before text extraction.
- Relationships are inferred from entity co-occurrence within the same paragraph.
- Co-occurrence indicates contextual association, not a verified real-world relationship.
- Extraction accuracy depends on document quality, language, and NLP model performance.

---

## 🔮 Future Enhancements

- Integrate transformer-based NLP models.
- Add OCR support for scanned documents.
- Implement semantic similarity-based relationship discovery.
- Introduce advanced knowledge graph filtering.
- Support additional document formats.
- Add entity disambiguation and relationship classification.

---

## 👩‍💻 Developer

**Veronika S.**

GitHub: [@Vero1410](https://github.com/Vero1410)

---

## 📄 License

This project is available for educational and portfolio purposes. A formal open-source license can be added when the repository's distribution terms are decided.

---

