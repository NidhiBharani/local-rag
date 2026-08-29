import sys
sys.path.append('/home/nidhi/code/qdrant-rag/code/ingest')
# print(sys.path)

from ingest_pdf import load_pdf_folder,chunk_pdf_docs

import torch
import argparse
from qdrant_client import QdrantClient
from qdrant_client.http import models
from langchain.vectorstores import Qdrant
# from langchain.embeddings import HuggingFaceBgeEmbeddings

from langchain.llms import OpenAI
from langchain.embeddings import OpenAIEmbeddings
import os

# #OpenAI API key 
os.environ["OPENAI_API_KEY"] = os.environ.get("OPENAI_API_KEY")

#for getting pdf filenames for caching.
import glob
#embedding
# embeddings = OpenAIEmbeddings() #default model

# def get_embedding(embeddings = OpenAIEmbeddings()):
#     embeddings = embeddings
#     return embeddings

# def create_db(folder_path, collection_name="vector_db", device="cuda", pdf_fileset=pdf_fileset):
#     # Initialize Qdrant client
#     qdrant_client = QdrantClient(url="http://localhost:6333")

#     # qdrant_client.create_collection(
#     #     collection_name=collection_name,
#     #     vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE, on_disk=True),
#     #     optimizers_config=models.OptimizersConfigDiff(memmap_threshold=20000),
#     #     on_disk_payload=True
#     # )

#     #device
#     print(device)
#     if device.lower() == 'cpu':
#         torch_device = torch.device('cpu')
#     elif device.lower() == 'cuda':
#         if torch.cuda.is_available():
#             torch_device = torch.device('cuda')
#         else:
#             print("CUDA is not available. Switching to 'cpu'.")
#             torch_device = torch.device('cpu')
#     else:
#         print("Invalid device specified. Defaulting to 'cpu'.")
#         torch_device = torch.device('cpu')

#     print(f"Selected device: {torch_device}")


#     # model_name = model_name
#     model_kwargs = {'device': torch_device}
#     encode_kwargs = {'normalize_embeddings': True}
#     # embeddings = HuggingFaceBgeEmbeddings(
#     #     model_name=model_name,
#     #     model_kwargs=model_kwargs,
#     #     encode_kwargs=encode_kwargs
#     # )

#     print("Starting preprocessing...")
#     # Get preprocessed documents using ingest module
#     docs = load_pdf_folder(folder_path=folder_path)
#     preprocessed_docs = chunk_pdf_docs(docs)

#     print("Starting Qdrant insertions...")
#     # Create Qdrant instance with embeddings and client
#     qdrant_instance = Qdrant(qdrant_client, collection_name, embeddings)

#     #add documents in the vector_db
#     qdrant_instance.add_documents(preprocessed_docs)

#     print("Successfully created the database and added the documents embedding.")
#     return(qdrant_instance)

def get_OpenAIembedding(model_name: str = "text-embedding-ada-002",
                        embedding_chunk_size = 1000 ):
    embeddings = OpenAIEmbeddings(model = model_name,
                                  chunk_size= embedding_chunk_size,
                                  )
    return embeddings
def clear_cache():
    qdrant_client = QdrantClient(url="http://localhost:6333")
    collection = qdrant_client.get_collection("vector_db")
    collection.clear_cache()
    
def embed_prompts():
    pass

def update_db():
    pass

def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--collection_name", type=str, default="vector_db")
    parser.add_argument("--model_name", type=str, default="BAAI/bge-large-en")
    parser.add_argument("--device", type=str, default="cpu", choices=["cpu", "cuda"])
    parser.add_argument("--folder_path", type=str,default="/home/nidhi/code/qdrant-rag/data/WW2_alternate_history" )

    args = parser.parse_args()
    create_db(args.folder_path, args.collection_name, args.device)

if __name__ == "__main__":
    main()
