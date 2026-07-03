# 🏥 Healthcare Agreement Auditing System

An AI-powered healthcare agreement auditing system that automates referral and invoice verification against contractual agreements using Retrieval-Augmented Generation (RAG).

The application extracts structured information from healthcare documents, retrieves relevant agreement clauses using semantic search, performs automated compliance checks, and provides an AI assistant for explaining audit decisions.

---

## ✨ Features

- 📄 Agreement-aware auditing using RAG
- 🧾 Automatic extraction of Referral and Invoice information
- 🔍 Semantic retrieval using ChromaDB + Sentence Transformers
- 🤖 Gemini-powered compliance verification
- 📋 Automated audit checklist generation
- 💬 AI chatbot for agreement and audit-related questions
- 🖥️ Interactive Streamlit dashboard

---

## 🏗️ System Workflow

```text
                  Agreement PDF
                        │
                        ▼
               Structure-based Chunking
                        │
                        ▼
             Sentence Transformer Embeddings
                        │
                        ▼
                    ChromaDB
                        │
                        │
Referral PDF            │             Invoice PDF
      │                 │                  │
      ▼                 │                  ▼
 Extract JSON           │           Extract JSON
      │                 │                  │
      └──────────────┬──┴───────────────┘
                     ▼
             Healthcare Audit Engine
                     │
       Python Checks + RAG + Gemini
                     │
                     ▼
              Audit Result (JSON)
                     │
                     ▼
             Streamlit Dashboard
                     │
                     ▼
              AI Agreement Chatbot
```

---

## 📋 Audit Checklist

The system verifies:

- Is the laboratory an authorized referral provider?
- Does the laboratory support the requested diagnostic test?
- Is the billing process compliant with the agreement?
- Is patient information consistent across referral and invoice?
- Do the referral and invoice dates match?

---

## 🛠️ Tech Stack

- Python
- Streamlit
- Google Gemini API
- ChromaDB
- SentenceTransformers (`all-MiniLM-L6-v2`)
- PyMuPDF
- pypdf
- JSON

---

## 📁 Project Structure

```text
Healthcare_Project/
│
├── app.py
├── requirements.txt
├── README.md
│
├── src/
│   ├── chunk_contract.py
│   ├── embed_contract.py
│   ├── extract_referral.py
│   ├── extract_invoice.py
│   ├── audit.py
│   └── chatbot.py
│
├── data/
│   ├── agreement.pdf
│   ├── referral.pdf
│   └── bill.pdf
│
├── outputs/
│   ├── agreement_chunks.json
│   ├── referral.json
│   ├── invoice.json
│   └── audit_result.json
│
└── chroma_db/
```

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/Healthcare-Agreement-Auditing-System.git
cd Healthcare-Agreement-Auditing-System
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

**Windows**

```bash
.venv\Scripts\activate
```

**Mac/Linux**

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GEMINI_API_KEY=YOUR_API_KEY
```

---

## ▶️ Running the Application

First, embed the agreement into ChromaDB (only once):

```bash
python src/chunk_contract.py
python src/embed_contract.py
```

Launch the Streamlit application:

```bash
streamlit run app.py
```

---

## 💬 AI Assistant

The chatbot can answer questions about:

- Agreement clauses
- Audit checklist
- Reasons behind PASS/FAIL decisions
- General agreement queries using RAG

Example questions:

```
Explain checklist 2
```

```
Why did checklist 1 fail?
```

```
What does the agreement say about billing?
```

---

## 📌 Future Improvements

- Support multiple healthcare agreements
- Upload agreement directly through the UI
- Export audit report as PDF
- Multi-turn conversational chatbot
- Highlight agreement clauses in the dashboard
- Faster response through model caching

---

## 👨‍💻 Author


Developed by **Srinidhi Prasanna**

GitHub: https://github.com/SrinidhiPras196

Developed as part of a Healthcare AI Internship project focusing on Retrieval-Augmented Generation (RAG), document intelligence, and healthcare compliance automation.