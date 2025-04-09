
import os
import tempfile
from pathlib import Path
import pandas as pd
import streamlit as st
from docx import Document
from pdf2image import convert_from_path
import pdfplumber
import pytesseract
import nltk

nltk.download("punkt")


class FileHandler:
    def __init__(self):
        self.supported_extensions = [".pdf", ".docx", ".xlsx", ".xls", ".txt"]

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
    st.markdown("Upload a file and define your own metadata schema.")

    fh = FileHandler()
    uploaded = st.file_uploader("Upload Document", type=fh.supported_extensions)

    if uploaded:
        text = fh.extract(uploaded)
        st.success(f"✅ File '{uploaded.name}' uploaded!")

        st.text_area("📄 Extracted Text Preview", value=text[:4000], height=250)

        st.markdown("---")
        st.subheader("🧩 Define Metadata Schema")

        if "custom_metadata_fields" not in st.session_state:
            st.session_state.custom_metadata_fields = []

        new_field = st.text_input("Add New Metadata Field", key="new_meta_field")
        if st.button("➕ Add Field"):
            if new_field and new_field not in st.session_state.custom_metadata_fields:
                st.session_state.custom_metadata_fields.append(new_field)

        for field in st.session_state.custom_metadata_fields:
            st.text_input(f"{field}", key=f"meta_{field}")

        if st.button("🧠 Save to Memory"):
            metadata = {
                field: st.session_state.get(f"meta_{field}", "")
                for field in st.session_state.custom_metadata_fields
            }

            st.session_state.knowledge_base = st.session_state.get("knowledge_base", [])
            st.session_state.knowledge_base.append({
                "filename": uploaded.name,
                "text": text,
                "metadata": metadata
            })

            st.success("✅ File and metadata saved to session.")
