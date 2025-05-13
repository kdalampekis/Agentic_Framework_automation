import base64
import os
import tempfile
import streamlit as st
from pathlib import Path
import pandas as pd
from docx import Document
from pdf2image import convert_from_path
import pdfplumber
import pytesseract
import nltk
from modules.embedder import Embedder
from modules.es_client import get_file_from_elastic
from modules.utils import upload_raw_file_to_elasticsearch
from elasticsearch import Elasticsearch
from modules.event_logger import log_event
from modules.auth import set_user_metadata_schema

nltk.download("punkt")

class FileHandler:
    def __init__(self):
        self.supported_extensions = [".pdf", ".docx", ".xlsx", ".xls", ".txt"]
        self.embedder = Embedder()

    def ocr_from_image(image):
        return pytesseract.image_to_string(image)

    def download_file(doc_id):
        file_content, filename = get_file_from_elastic(doc_id)
        st.download_button(
            label="Download File",
            data=file_content,
            file_name=filename,
            mime="application/octet-stream"
        )

    def get_file_link(doc_id):
        file_content, filename = get_file_from_elastic(doc_id)
        b64 = base64.b64encode(file_content).decode()
        href = f'<a href="data:file/octet-stream;base64,{b64}" download="{filename}">Download {filename}</a>'
        return href

    @staticmethod
    def render_source_links(sources):
        if not sources:
            return
        shown = set()  # Deduplicate only within this call
        st.markdown("#### 📎 Sources")
        for source in sources:
            doc_id = source.get("id")
            filename = source.get("name", "Untitled")
            if isinstance(filename, list):
                filename = " ".join(filename)

            # Only skip if this filename has already been shown *in this call*
            if filename in shown:
                continue
            shown.add(filename)

            # ✅ Stable, deterministic keys
            preview_key = f"preview_btn_{doc_id}"
            download_button_key = f"download_btn_{doc_id}"
            download_file_key = f"download_file_btn_{doc_id}"

            if st.button(f"🔍 Προεπισκόπηση {filename}", key=preview_key):
                st.session_state.preview_doc = doc_id
                st.session_state.preview_filename = filename
                st.session_state.preview_index = source.get("index")
                st.rerun()

            with st.expander(f"📎 Λήψη αρχείου: {filename}", expanded=False):
                if st.button("⬇️ Κατέβασε τώρα", key=download_button_key):
                    index = source.get("index")
                    file_content, true_filename = get_file_from_elastic(doc_id, index=index)
                    st.download_button(
                        label=f"📄 Λήψη {true_filename}",
                        data=file_content,
                        file_name=true_filename,
                        mime="application/octet-stream",
                        key=download_file_key
                    )

    def extract_text_from_pdf(self, file_path):
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                images = convert_from_path(file_path, dpi=300)
                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text() or ""
                    if len(page_text.strip()) < 100 or page_text.count(" ") < 10:
                        ocr_text = pytesseract.image_to_string(images[i])
                        text += ocr_text + "\n"
                    else:
                        text += page_text + "\n"
        except Exception as e:
            text += f"[Error extracting PDF: {e}]"
        return text

    def extract_text_from_docx(self, file_path):
        try:
            doc = Document(file_path)
            return "\n".join([para.text for para in doc.paragraphs])
        except Exception as e:
            return f"[Error extracting DOCX: {e}]"

    def extract_text_from_xlsx(self, file_path):
        try:
            dfs = pd.read_excel(file_path, sheet_name=None)
            text = ""
            for sheet_name, df in dfs.items():
                row_strings = df.astype(str).apply(lambda row: ' | '.join(row), axis=1)
                text += f"--- Sheet: {sheet_name} ---\n"
                text += row_strings.str.cat(sep='\n') + "\n"
            return text
        except Exception as e:
            return f"[Error extracting XLSX: {e}]"

    def extract_text_from_txt(self, file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            return f"[Error reading TXT file: {e}]"

    def extract(self, uploaded_file):
        suffix = Path(uploaded_file.name).suffix.lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.read())
            tmp_path = tmp.name

        if suffix == ".pdf":
            content = self.extract_text_from_pdf(tmp_path)
        elif suffix == ".docx":
            content = self.extract_text_from_docx(tmp_path)
        elif suffix in [".xlsx", ".xls"]:
            content = self.extract_text_from_xlsx(tmp_path)
        elif suffix == ".txt":
            content = self.extract_text_from_txt(tmp_path)
        else:
            content = "❌ Unsupported file type."

        os.remove(tmp_path)
        return content


def render():
    st.title("📁 Upload & Tag Knowledge Base")

    with st.expander("🔠 Step 1: Name your Vector Index", expanded=True):
        if "vector_index_name" not in st.session_state:
            st.session_state.vector_index_name = "default_vector_index"
        index_name = st.text_input("Index Name", value=st.session_state.vector_index_name)
        st.session_state.vector_index_name = index_name

    with st.expander("🏷️ Step 2: Define Metadata Schema", expanded=True):
        if "schema_fields" not in st.session_state:
            st.session_state.schema_fields = []

        new_field = st.text_input("Add metadata field", placeholder="e.g., topic")
        if st.button("➕ Add Metadata Field"):
            if new_field and new_field not in st.session_state.schema_fields:
                st.session_state.schema_fields.append(new_field)
                user_id = st.session_state.get("user_id", "anonymous")
                # Save schema to DB when changed
                set_user_metadata_schema(user_id, st.session_state.schema_fields)

        if st.session_state.schema_fields:
            st.markdown("#### Current Metadata Fields")
            for i, field in enumerate(st.session_state.schema_fields):
                col1, col2 = st.columns([8, 2])
                with col1:
                    st.text_input(f"Field {i+1}", value=field, disabled=True)
                with col2:
                    if st.button("🗑 Remove", key=f"remove_{i}"):
                        st.session_state.schema_fields.pop(i)
                        st.rerun()
        if st.button("🧹 Reset All Fields"):
            st.session_state.schema_fields = []

    with st.expander("📤 Step 3: Upload & Tag Document", expanded=True):
        fh = FileHandler()
        uploaded = st.file_uploader("Choose a file", type=fh.supported_extensions)

        if uploaded:
            st.success(f"✅ File '{uploaded.name}' uploaded successfully.")
            user_id = st.session_state.get("user_id", "anonymous")
            log_event(user_id, "file_uploaded", f"Uploaded file: {uploaded.name}")

            raw_text = fh.extract(uploaded)
            st.text_area("Preview Extracted Text", value=raw_text[:3000], height=250)

            st.radio("Metadata Mode", ["Manual", "Auto-Infer"], key="metadata_mode")

            metadata_values = {}
            all_filled = True

            if st.session_state.metadata_mode == "Manual":
                st.markdown("### ✍️ Enter Metadata for this File")
                for field in st.session_state.schema_fields:
                    val = st.text_input(f"{field}", key=f"meta_{field}")
                    metadata_values[field] = val
                    if not val.strip():
                        all_filled = False
            else:
                st.markdown("### 🤖 Inferred Metadata")
                from modules.auto_metadata import infer_metadata
                inferred = infer_metadata(raw_text)
                for key, val in inferred.items():
                    st.text_input(f"{key}", value=val, disabled=True)
                    metadata_values[key] = val

            # Optional fields
            st.markdown("### 🔽 Optional Metadata")
            subtopic = st.text_input("Subtopic (Optional)")
            publish_date = st.date_input("Published Date (Optional)", value=None)
            tags = st.multiselect("Tags (Optional)", ["policy", "tourism", "report", "internal", "external"])

            if subtopic:
                metadata_values["subtopic"] = subtopic
            if publish_date:
                metadata_values["published_date"] = str(publish_date)
            if tags:
                metadata_values["tags"] = tags

            # 🔐 Access Control
            metadata_values["access_level"] = st.session_state.get("access_level", "public")

            if not st.session_state.schema_fields:
                st.warning("⚠️ Define metadata schema above before indexing.")
            elif not all_filled:
                st.warning("⚠️ Fill in all required metadata fields.")

            if all_filled and st.button("📥 Save & Index Document"):
                es_client = Elasticsearch(
                    "https://aa4d061b-9f6a-46e1-b915-19021b33a71f.6131b73286f34215871dfad7254b4f7d.databases.appdomain.cloud:30372",
                    basic_auth=("ibm_cloud_6efa9c37_7f9c_4326_8ed3_e1ca47b609a9", "ZptH9D2ERoGTdf8K0m3pDhM5CnIEIFi8"),
                    verify_certs=False,
                    request_timeout=6000
                )

                raw_index_name = f"{st.session_state.vector_index_name}_raw"
                for index in [raw_index_name, st.session_state.vector_index_name]:
                    if not es_client.indices.exists(index=index):
                        es_client.indices.create(index=index)
                        st.info(f"Created index: `{index}`")

                doc_id = upload_raw_file_to_elasticsearch(uploaded, es_client, index=raw_index_name)
                print(doc_id)
                embedder = Embedder()
                chunks = embedder.process_document_with_link(raw_text, metadata_values, doc_id, uploaded.name)

                for i, chunk in enumerate(chunks):
                    es_client.index(index=st.session_state.vector_index_name, id=f"{doc_id}_{i}", document=chunk)

                st.success("🎉 File and its vector chunks indexed successfully!")
                log_event(user_id, "document_indexed",
                          f"Indexed file: {uploaded.name} into {st.session_state.vector_index_name}")

                # ✅ Save vector index to user's profile (append to list if new)
                user_id = st.session_state.get("user_id")
                from modules.auth import get_user_vector_indexes, set_user_vector_indexes

                if user_id:
                    existing_indexes = get_user_vector_indexes(user_id) or []
                    current_index = st.session_state.vector_index_name

                    if current_index not in existing_indexes:
                        updated_indexes = list(set(existing_indexes + [current_index]))
                        set_user_vector_indexes(user_id, updated_indexes)
                        st.success(f"📌 Index `{current_index}` added to your profile.")
                    else:
                        st.info(f"ℹ️ Index `{current_index}` already registered in your profile.")
                else:
                    st.warning("⚠️ Could not associate index with user — please log in first.")
