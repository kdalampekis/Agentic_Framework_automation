import os
import json
import shutil
import zipfile
from datetime import datetime
from pathlib import Path


def export_assistant_bundle(session_state):
    export_dir = Path("export_bundle")
    export_dir.mkdir(exist_ok=True)

    # Export assistant config
    config_data = session_state.get("assistant_config", {})
    (export_dir / "assistant_config.json").write_text(
        json.dumps(config_data, indent=2, ensure_ascii=False)
    )

    # Export chat history
    chat_history = session_state.get("chat_history", [])
    with open(export_dir / "chat_history.jsonl", "w", encoding="utf-8") as f:
        for entry in chat_history:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # Export feedback log (if exists)
    feedback_log_path = Path("feedback_log.jsonl")
    if feedback_log_path.exists():
        shutil.copy(feedback_log_path, export_dir / "feedback_log.jsonl")

    # Export metadata schema (if exists)
    metadata = session_state.get("schema_fields", [])
    if metadata:
        (export_dir / "metadata_schema.json").write_text(
            json.dumps(metadata, indent=2, ensure_ascii=False)
        )

    # Export uploaded files
    kb_dir = Path("uploaded_files")
    if kb_dir.exists():
        kb_export_dir = export_dir / "knowledge_base"
        kb_export_dir.mkdir(exist_ok=True)
        for file in kb_dir.glob("*"):
            shutil.copy(file, kb_export_dir / file.name)

    # Export user action logs (if exists)
    logs_path = Path("user_logs.jsonl")
    if logs_path.exists():
        shutil.copy(logs_path, export_dir / "user_logs.jsonl")

    # Create ZIP archive
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"assistant_bundle_{timestamp}.zip"
    zip_path = Path(zip_filename)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file in export_dir.rglob("*"):
            zipf.write(file, file.relative_to(export_dir))

    return zip_path

