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
    es_client = get_es_client()
    res = es_client.get(index=index, id=doc_id)
    file_content = base64.b64decode(res["_source"]["file_base64"])

    raw_filename = res["_source"]["filename"]

    # Force filename to always be a string
    if isinstance(raw_filename, list):
        filename = raw_filename[0] if len(raw_filename) == 1 else "_".join(raw_filename)
    else:
        filename = raw_filename

    return file_content, filename


