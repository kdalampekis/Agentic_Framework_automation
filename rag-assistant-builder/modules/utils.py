import os
import tempfile

import streamlit as st
import time
import base64
import uuid
import mimetypes
from pathlib import Path
from slugify import slugify
from elasticsearch import Elasticsearch

def simulate_typing(response_text: str, delay: float = 0.02, font_color: str = "#000000", font_family: str = "Sans-serif"):
    output = ""
    placeholder = st.empty()
    for char in response_text:
        output += char
        placeholder.markdown(
            f'''
            <div style="
                padding: 10px;
                background-color: #f0f0f0;
                border-radius: 10px;
                color: {font_color};
                font-family: {font_family};
            ">
                {output}
            </div>
            ''',
            unsafe_allow_html=True
        )
        time.sleep(delay)
    return output




def upload_raw_file_to_elasticsearch(uploaded_file, es_client: Elasticsearch, index: str = "raw_documents") -> str:
    """
    Uploads the raw uploaded file (any type) to Elasticsearch as base64.
    Returns a unique doc_id that can be used to associate chunks later.
    """

    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp:
        uploaded_file.seek(0)
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    # Store full doc
    file_bytes = open(tmp_path, "rb").read()
    print(f"File size: {len(file_bytes)} bytes")
    encoded_file = base64.b64encode(file_bytes).decode("utf-8")
    filetype = mimetypes.guess_type(uploaded_file.name)[0] or "application/octet-stream"

    # Get filename and file type
    uploaded_file.seek(0)
    filename = uploaded_file.name
    suffix = Path(filename).suffix.lower()

    # Create clean unique ID
    base_id = slugify(Path(filename).stem)
    doc_id = f"{base_id}-{uuid.uuid4().hex[:6]}"

    # Build the document
    doc = {
        "doc_id": doc_id,
        "filename": filename,
        "extension": suffix,
        "filetype": filetype,
        "file_base64": encoded_file
    }

    # Upload to raw document index
    es_client.index(index=index, id=doc_id, document=doc)

    return doc_id
