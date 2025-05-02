import streamlit as st

def render():
    st.title("🗂️ Knowledge Base Configuration")
    st.markdown("Define your custom metadata fields and select a name for your index.")

    if "schema_fields" not in st.session_state:
        st.session_state.schema_fields = []
    if "vector_index_name" not in st.session_state:
        st.session_state.vector_index_name = "default_vector_index"
    if "access_level" not in st.session_state:
        st.session_state.access_level = "public"

    st.text_input("🔠 Vector Index Name", value=st.session_state.vector_index_name,
                  key="vector_index_name_input",
                  help="This name will be used as your document chunk index in Elasticsearch.")
    st.session_state.vector_index_name = st.session_state.vector_index_name_input

    st.selectbox("🔐 Default Access Level for Uploads", ["public", "internal", "admin"],
                 key="access_level", help="This will be stored in metadata as 'access_level'.")

    st.markdown("### 🏷️ Define Metadata Schema Fields")
    with st.form("metadata_schema_form"):
        new_field = st.text_input("Add a new metadata field", placeholder="e.g., topic, department, language")
        submitted = st.form_submit_button("➕ Add Field")
        if submitted and new_field and new_field not in st.session_state.schema_fields:
            st.session_state.schema_fields.append(new_field)

    if st.session_state.schema_fields:
        st.markdown("#### ✅ Active Metadata Fields:")
        for i, field in enumerate(st.session_state.schema_fields):
            col1, col2 = st.columns([8, 2])
            with col1:
                st.text_input(f"Field {i+1}", value=field, disabled=True)
            with col2:
                if st.button("🗑️ Remove", key=f"remove_{i}"):
                    st.session_state.schema_fields.pop(i)
                    st.experimental_rerun()

    if st.button("🧹 Reset Schema"):
        st.session_state.schema_fields = []
        st.success("Schema reset.")