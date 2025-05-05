import os
import json
import shutil
import zipfile
import sqlite3
from pathlib import Path
from datetime import datetime
import streamlit as st
from elasticsearch import Elasticsearch
from dotenv import load_dotenv

load_dotenv()


def export_assistant_config():
    user_id = st.session_state.get("user_id")
    if not user_id:
        st.warning("❌ User not identified.")
        return

    export_dir = Path("export_bundle")
    export_dir.mkdir(exist_ok=True)

    # 🧠 Assistant config
    config_data = st.session_state.get("assistant_config", {})
    (export_dir / "assistant_config.json").write_text(json.dumps(config_data, indent=2, ensure_ascii=False))

    # 💬 Chat history from DB
    conn = sqlite3.connect("data/assistant_feedback.db")
    c = conn.cursor()
    c.execute("SELECT role, message, timestamp FROM history WHERE user_id = ?", (user_id,))
    history = [{"role": r, "content": m, "timestamp": t} for r, m, t in c.fetchall()]
    with open(export_dir / "chat_history.jsonl", "w", encoding="utf-8") as f:
        for entry in history:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # ✅ Feedback log
    if Path("feedback_log.jsonl").exists():
        shutil.copy("feedback_log.jsonl", export_dir / "feedback_log.jsonl")


    # 🏷️ Metadata schema
    metadata_fields = st.session_state.get("schema_fields", [])
    if metadata_fields:
        (export_dir / "metadata_schema.json").write_text(json.dumps(metadata_fields, indent=2, ensure_ascii=False))

    # 🔎 Index name
    c.execute("SELECT vector_index FROM users WHERE id = ?", (user_id,))
    result = c.fetchone()
    index_name = result[0] if result else None
    if index_name:
        (export_dir / "vector_index.txt").write_text(index_name)

        # 🧾 Get raw docs from ES
        es = Elasticsearch(
            os.getenv("ELASTICSEARCH_HOST"),
            basic_auth=(os.getenv("ELASTICSEARCH_USERNAME"), os.getenv("ELASTICSEARCH_PASSWORD")),
            verify_certs=False,
            request_timeout=60
        )
        raw_index = f"{index_name}_raw"
        if es.indices.exists(index=raw_index):
            raw_docs = es.search(index=raw_index, query={"match_all": {}}, size=1000)["hits"]["hits"]
            kb_export = export_dir / "knowledge_base"
            kb_export.mkdir(exist_ok=True)
            for doc in raw_docs:
                source = doc["_source"]
                name = source.get("filename", f"doc_{doc['_id']}.json")
                with open(kb_export / name, "w", encoding="utf-8") as f:
                    json.dump(source, f, indent=2, ensure_ascii=False)

        # 📊 User logs from DB
    conn = sqlite3.connect("data/assistant_logs.db")
    c = conn.cursor()
    c.execute("SELECT event_type, description, timestamp FROM event_logs WHERE user_id = ?", (user_id,))
    logs = [{"action": a, "details": d, "timestamp": t} for a, d, t in c.fetchall()]
    with open(export_dir / "user_logs.jsonl", "w", encoding="utf-8") as f:
        for log in logs:
            f.write(json.dumps(log, ensure_ascii=False) + "\n")

    conn.close()

    # 📦 Zip it
    zip_name = f"assistant_bundle_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
    zip_path = Path(zip_name)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file in export_dir.rglob("*"):
            zipf.write(file, file.relative_to(export_dir))

    # 💾 UI button
    st.success("✅ Bundle created successfully!")
    st.download_button("📥 Download Assistant Bundle", zip_path.read_bytes(), file_name=zip_name)
