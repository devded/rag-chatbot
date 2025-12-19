import streamlit as st
import pandas as pd
from services import VectorDBService

def render_inspector(services):
    st.header("🔍 Vector DB Inspector")
    chroma_dir_inspector = st.text_input('ChromaDB Directory', value='./chromadb_store', help='Path to inspect', key='inspector_chroma_dir')
    
    vector_service = VectorDBService(chroma_dir=chroma_dir_inspector)

    try:
        collections = vector_service.get_collections()
    except Exception as e:
        st.error(f"Error connecting to ChromaDB: {e}")
        st.stop()

    if not collections:
        st.warning("No collections found in this ChromaDB instance.")
    else:
        collection_names = [c.name for c in collections]
        # Automatically select the first collection
        selected_collection_name = collection_names[0] if collection_names else None

        if selected_collection_name:
            try:
                st.success(f"Displaying data for collection: **`{selected_collection_name}`**")
                
                with st.spinner("Loading data..."):
                    data = vector_service.get_collection_data(selected_collection_name)
                    
                    if not data['ids']:
                        st.info("This collection is empty.")
                    else:
                        st.metric("Total Documents", len(data['ids']))
                        
                        df = pd.DataFrame({
                            'ID': data['ids'],
                            'Document': [doc[:500] + '...' if doc and len(doc) > 500 else doc for doc in data['documents']],
                            'Metadata': [str(meta) for meta in data['metadatas']]
                        })
                        
                        st.dataframe(df, height=600, width='stretch')
                                
            except Exception as e:
                st.error(f"Error fetching collection data: {e}")
