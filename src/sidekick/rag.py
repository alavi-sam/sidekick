import ollama
from sidekick.documents import chunk_markdown, read_file
from sidekick.db import Database
from glob import glob

EMBEDDING_MODEL = 'embeddinggemma-2:270m'
FOLDERS = ['data/notes', 'data/documents']


def create_embedding(documents: list[str]):
    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=documents
    )

    return response.embeddings


def insert_document(db: Database, path: str):
    chunks = chunk_markdown(read_file(path))
    texts = [chunk.page_content for chunk in chunks]
    embeddings = create_embedding(texts) if texts else []

    documents = [
        {'content': text, 'embedding': embedding}
        for text, embedding in zip(texts, embeddings)
    ]

    with db.connection.transaction():
        document_id = db.insert_document(path)
        db.insert_document_embedding(document_id=document_id, documents=documents)


def insert_documents(db: Database):
    paths = [path for folder in FOLDERS for path in glob(f'{folder}/*.md')]

    for path in paths:
        insert_document(db, path)

    # No files usually means the wrong working directory, so don't wipe everything.
    if paths:
        db.delete_missing_documents(paths)
