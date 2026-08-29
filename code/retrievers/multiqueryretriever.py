import sys
sys.path.append('/home/nidhi/code/qdrant-rag/code/embed')
sys.path.append('/home/nidhi/code/qdrant-rag/code/app')

from vectorstore import QdrantCollection

#database related
from embed_pdf import get_OpenAIembedding
from qdrant_client import QdrantClient
from langchain.vectorstores import Qdrant

#llm related 
from llm import get_llm

#retriever related
from langchain.retrievers.multi_query import MultiQueryRetriever

#logging
import logging

##Actual Code.
#use vectorestore to get collection
# collection = QdrantCollection.fetch_or_create_collection("Alternate History")

# #llm model. 
# #This model can be different from the RAG llm. We care just using it for generating queries.
# #prefer smaller local model for production.

# model = get_llm() #default model name, max_tokens and temperature.

# #retriever
# retriever_from_llm = MultiQueryRetriever.from_llm(
#     retriever=collection.as_retriever(), 
#     llm=model
# )

llm = get_llm()

def get_multiqueryretriever(collection_name = "Alternate History",
                            llm= llm):

    collection = QdrantCollection.fetch_or_create_collection(collection_name)
    
    retriever = MultiQueryRetriever.from_llm(
    retriever=collection.as_retriever(), 
    llm=llm
    )

    return retriever

# retriever = get_multiqueryretriever()

# #question
# question = "Why is the sky blue?"

# # Set logging for the queries
# logging.basicConfig()
# logging.getLogger("langchain.retrievers.multi_query").setLevel(logging.INFO)

# #use retriever to get related chunks for the queries.
# unique_docs = retriever.get_relevant_documents(query=question)
# print(len(unique_docs))
# print(unique_docs)
