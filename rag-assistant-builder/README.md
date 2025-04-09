# RAG Assistant Builder 🧠💬

A fully customizable Streamlit-based platform that allows users to design, configure, and deploy their own Retrieval-Augmented Generation (RAG) assistants. This app enables personalized UI themes, dynamic knowledge base construction with metadata, flexible model tuning, and real-time chat using vector search and LLMs.

---
 Names:

 Autobuilder.AI 
 
 AgentForge 
 
 AIGineer

## 🚀 Features

### 🧩 Assistant UI Customizer
- Upload your own background image, video, or HTML.
- Set assistant title and welcome message.
- Add predefined example questions.

### 📂 Knowledge Base Builder
- Upload documents (`.pdf`, `.docx`, `.xlsx`, `.txt`).
- Extract, chunk, and embed text automatically.
- Assign metadata (policy, section, tags).
- Preview uploaded files with metadata.

### 🧠 RAG Chat Engine
- Automatically boosts relevant metadata in queries.
- Semantic vector search via KNN + section & policy scoring.
- Uses LLM to generate accurate, structured answers.

### ⚙️ LLM + Retrieval Configurator
- Adjust temperature, top_k, top_p, max_tokens.
- Choose embedding model.
- Control retrieval parameters like chunk count and metadata boosts.

### 💬 Chat Interface
- Natural conversation with RAG assistant.
- Export chat history.
- Optional typewriter effect for realism.

---

## 📁 Folder Structure
```
rag-assistant-builder/
├── app.py                     # Main Streamlit app
├── modules/                   # Modular backend logic
│   ├── ui_customizer.py       # Frontend theme controls
│   ├── uploader.py            # File parsing & metadata tagging
│   ├── embedder.py            # Chunking + embedding
│   ├── rag_pipeline.py        # Search & generation pipeline
│   ├── metadata_handler.py    # Infers metadata from query
│   ├── config.py              # Manages user/session config
├── assets/                    # Background images or media
│   └── default_background.jpg
├── .streamlit/                # UI theming & secrets
│   └── config.toml
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

---

## 🛠️ Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/rag-assistant-builder.git
cd rag-assistant-builder
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
streamlit run app.py
```

---

## 🔮 Future Enhancements
- Save/load assistant projects (.json)
- Feedback buttons for responses
- Assistant export for other platforms
- Multi-language UI toggle
- Authentication & assistant sharing

---

## 🧑‍💻 Contributors
- [Dalampekis Konstantinos]

---

## 📄 License
MIT License 
