# 🔧 RAG & Agent Builder Platform

A powerful no-code platform for building and deploying AI assistants and agents. Whether you're creating a retrieval-based customer support bot or a multi-agent workflow automation system, this tool helps you build intelligent systems — visually, without writing any code.

---

## 🚀 Core Features

### 🧩 Assistant UI Customizer
- Upload background image, video, or HTML
- Set title and welcome message
- Define example starter questions

### 📂 Knowledge Base Builder
- Upload and parse `.pdf`, `.docx`, `.xlsx`, `.txt` documents
- Extract and chunk text automatically
- Add custom metadata: `policy`, `section`, `doc_type`, etc.
- Tag documents for smarter retrieval

### 🧠 Metadata-Aware RAG Pipeline
- Vector-based semantic search with metadata boosting
- Dynamic prompt construction
- Retrieval + Generation using any LLM (IBM Watsonx, HuggingFace, etc.)
- Streaming answer output with optional typewriter effect

### ⚙️ LLM & Retrieval Configuration Panel
- Tune generation: `temperature`, `top_k`, `top_p`, `max_tokens`
- Configure retrieval: `K`, `embedding model`, metadata scoring
- Toggle boosting strategies for `policy`, `section`, etc.

### 💬 Chat Interface
- Ask questions and get structured answers
- Preserve chat history
- Export entire conversation as `.txt`

---

## 🧠 Future Agent Features (Planned)

### 🤖 No-Code Agent Framework (Phase 2+)
- Drag-and-drop agent builder
- Define tools: API calls, emails, internal services
- Create multi-step workflows using agents

### 🕸️ Multi-Agent Orchestration (Phase 3+)
- Visual canvas to link agents
- Assign roles, memory, tools
- Schedule or event-based triggers

### 📦 Use Case Templates
- HR Assistant, Support Bot, Legal Advisor, etc.
- Customize via UI input — auto-generates logic + UI

---

## 📁 Folder Structure
```
rag-agent-platform/
├── app.py                     # Main Streamlit app
├── modules/                   # Modular backend logic
│   ├── ui_customizer.py       # Frontend theming
│   ├── uploader.py            # File & metadata handling
│   ├── embedder.py            # Chunking & embedding
│   ├── metadata_handler.py    # Query metadata inference
│   ├── rag_pipeline.py        # Search & LLM integration
│   ├── config.py              # App config management
├── assets/                    # Backgrounds, logos, etc.
├── .streamlit/                # UI config
├── requirements.txt           # Dependencies
└── README.md                  # Project info
```

---

## 🛠️ Getting Started
```bash
git clone https://github.com/yourusername/rag-agent-platform.git
cd rag-agent-platform
pip install -r requirements.txt
streamlit run app.py
```

---

## 🌐 Long-Term Vision
> "From idea to deployed multi-agent system in minutes — no code required."

---

## 🧑‍💻 Contributors
- [Dalampekis Konstantinos]

---

## 📄 License
MIT License 
```
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
...
```

---

## 📜 Disclaimer
This project is an experimental platform and is not intended for production use. Use at your own risk.

---
```
