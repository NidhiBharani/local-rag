#Streamlit
import streamlit as st
import time
import langchain

import sys
sys.path.append('/home/nidhi/code/qdrant-rag/code/ingest')
sys.path.append('/home/nidhi/code/qdrant-rag/code/embed')
sys.path.append('/home/nidhi/code/qdrant-rag/code/llm')
sys.path.append('/home/nidhi/code/qdrant-rag/code')

#ingest
from ingest_pdf import docs_to_add, get_folder_contents

#embedding model
# from langchain.embeddings import OpenAIEmbeddings
from embed_pdf import get_OpenAIembedding

#Database related imports
from qdrant_client import QdrantClient
from langchain.vectorstores import Qdrant
from vectorstore import QdrantCollection

#prompts
from prompts import basic_prompt

#llm
from llm import get_llm

#chain
from langchain.chains import RetrievalQA

#retriever
from retrievers.multiqueryretriever import get_multiqueryretriever

#for exception handling
from urllib.error import URLError
from collections import defaultdict

#set defaults for session_state
defaults = {
    "folder_path" : "/home/nidhi/code/qdrant-rag/data/WW2_alternate_history",
    "collection_name" : "Alternate History",
    "llm" : "",
    "embedding" : "",
    "context" : "",
    "chain" : None,
    "messages" : [],
    "old_folder_contents" : [],
    "collection" : None
   }

for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


#get collection name and folder path from st.session_state and pass it to update_collection
#I could write it directly but cannot pass st.session_state.collection_name as argument. 
collection_name = "Alternate History",
folder_path = "/home/nidhi/code/qdrant-rag/data/WW2_alternate_history"

@st.cache_resource
def update_collection(old_folder_contents: list,
                      collection_name = collection_name,
                      folder_path = "folder_path",
                      ):
    
    docs = docs_to_add(folder_path,
                       old_folder_contents)
    
    #initialize collection or get it if it already exists.
    collection = QdrantCollection(collection_name = collection_name,
                                  folder_path = folder_path)
    
    #upsert collection
    collection.upsert_collection(docs)

    st.session_state[old_folder_contents] = get_folder_contents(folder_path)

    print("Collection updated.")
    print("session state updated- old_folder_contents")

#replace this with something advanced later
def llm_cache():
    from langchain.cache import InMemoryCache
    langchain.llm_cache = InMemoryCache()

def clear_cache():
     #didn't test it but should work
    #  langchain.llm_cache.clear()
     
  if not st.session_state["llm"]:
    st.warning("Could not find llm to clear cache of")
  llm = st.session_state["llm"]
  llm_string = llm._get_llm_string()
  langchain.llm_cache.clear(llm_string=llm_string)


def reset_app():
    st.session_state['query'] = ""
    st.session_state['messages'].clear()
    st.session_state['collection'] = None


try:
    llm_cache()
    prompt = basic_prompt()

    with st.sidebar:
        st.write("## LLM Settings")
        ##st.write("### Prompt") TODO make possible to change prompt
        st.write("Change these before you run the app!")
        st.slider("Number of Tokens", 100, 8000, 400, key="max_tokens")

        st.write("## Retrieval Settings")
        st.write("Feel free to change these anytime")
        st.slider("Number of Context Documents", 2, 20, 2, key="num_context_docs")
        st.slider("Distance Threshold", .1, .9, .5, key="distance_threshold", step=.1)

        st.write("## App Settings")
        st.button("Clear Chat", key="clear_chat", on_click=lambda: st.session_state['messages'].clear())
        st.button("Clear Cache", key="clear_cache", on_click=clear_cache)
        st.button("New Conversation", key="reset", on_click=reset_app)

    st.title("RAG")
    st.write("**Ask me something!**")
    question = st.text_input("Question", key="question")

    if st.button("Chat!"):
        with st.spinner("Loading information from data source...."):
            time.sleep(3)
            
            #collection
            client = QdrantClient("localhost", port=6333)
            collection_instance = Qdrant(client, 
                                         collection_name = collection_name,
                                         embeddings = get_OpenAIembedding())
            
            st.session_state["collection"] = collection_instance
            
            print(">>>>>>>>>>>>>>>>>>>")
            print(st.session_state["llm"])
            print(">>>>>>>>>>>>>>>>>>>>")
            if st.session_state["llm"] is not None:
                tokens = st.session_state["max_tokens"]
                print("Tokens ready!")
                st.session_state["llm"] = get_llm(max_tokens=tokens)
                print(st.session_state["llm"])

            if st.session_state["embedding"]:
                st.session_state["embedding"] = get_OpenAIembedding()

            try:
                llm = st.session_state["llm"]
                embedding = st.session_state["embedding"]
                retriever = get_multiqueryretriever(collection_name = collection_name,
                                                    llm = llm)
                chain = RetrievalQA.from_chain_type(
                    llm = llm,
                    chain_type= "stuff",
                    retriever = retriever,
                    return_source_documents = True
                )
                # chain = create_retrieval_qa(collection_name="Alternate_History",
                #                             llm_model =st.session_state["llm"] ,
                #                             embedding_model= st.session_state["embedding"],
                #                             )
                
                st.session_state['chain'] = chain

                #print(st.session_state['chain'])
                
            except AttributeError:
                st.info("Please ask a question. I cannot read minds. Yet :)")
                st.stop()

            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

                    print(st.session_state.messages) #so far info anout the llm model
                    print("**************")

            
            with st.chat_message("Answer"):
                    message_placeholder = st.empty()
                    st.session_state['context'], st.session_state['response'] = [], ""
                    chain = st.session_state['chain']

                    result = chain({"query": question})

                    st.markdown(result["result"])
                    st.session_state['context'], st.session_state['response'] = result['source_documents'], result['result']
                      
                    print("------------")
                    print(st.session_state['context'])
                    print("-------------")

except URLError as e:
    st.error(
        """
        **This demo requires internet access.**
        Connection error: %s
        """
        % e.reason
    )

    
