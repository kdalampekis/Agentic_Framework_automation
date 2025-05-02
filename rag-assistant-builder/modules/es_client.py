from elasticsearch import Elasticsearch
import os

def get_es_client():
    return Elasticsearch(
        os.getenv("ELASTICSEARCH_HOST"),
        basic_auth=(os.getenv("ELASTICSEARCH_USERNAME"), os.getenv("ELASTICSEARCH_PASSWORD")),
        verify_certs=False,
        request_timeout=6000
    )


