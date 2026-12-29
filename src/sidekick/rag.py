import ollama
from langchain_text_splitters.base import Document
from sidekick.documents import chunk_markdown, read_file
from sidekick.db import Database
from glob import glob

EMBEDDING_MODEL = 'embeddinggemma-2:270m'


def create_embedding(documents: list[str]):
    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=documents
    )

    return response.embeddings


def insert_documents(path: str):
    files = glob()

if __name__ == '__main__':
    db = Database()
    path = 'data/documents/cabin-guide.md'
    file = read_file(path)
    chunks = chunk_markdown(file)
    print(chunks[0])
    response = create_embedding([chunk.page_content for chunk in chunks])
    documents = [
        {
            'content': chunk.page_content,
            'embedding': embedding
        } for chunk, embedding in zip(chunks, response)
    ]
    doc_id = db.insert_document(path)
    db.insert_document_embedding(document_id=doc_id, documents=documents)