import base64

import streamlit as st
from elasticsearch import Elasticsearch
import os

def get_es_client():
    return Elasticsearch(
        os.getenv("ELASTICSEARCH_HOST"),
        basic_auth=(os.getenv("ELASTICSEARCH_USERNAME"), os.getenv("ELASTICSEARCH_PASSWORD")),
        verify_certs=False,
        request_timeout=6000
    )


@st.cache_data(show_spinner="🔍 Ανάκτηση αρχείου...")
def get_file_from_elastic(doc_id, index):
    try:
        es_client = get_es_client()
        res = es_client.get(index=index, id=doc_id)
        print(index)
        file_base64 = res["_source"].get("file_base64", None)
        if file_base64 is None:
            # print("[ERROR] file_base64 field missing in ES document!")
            return b"", "unknown_filename.txt"

        file_content = base64.b64decode(file_base64)
        print(f"[DEBUG] Decoded file content length: {len(file_content)} bytes")

        raw_filename = res["_source"].get("filename", "unknown_filename.txt")

        # Ensure filename is always a string
        if isinstance(raw_filename, list):
            filename = raw_filename[0] if len(raw_filename) == 1 else "_".join(raw_filename)
        else:
            filename = raw_filename

        print(f"[DEBUG] Returning file: {filename}")
        return file_content, filename

    except Exception as e:
        print(f"[ERROR] Failed to fetch file from Elastic: {e}")
        return b"", "error.txt"



