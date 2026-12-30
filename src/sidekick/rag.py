from hashlib import sha256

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


def hash_text(text: str) -> str:
    # Includes the model name, so switching models re-embeds everything.
    return sha256(f'{EMBEDDING_MODEL}\n{text}'.encode()).hexdigest()


def insert_document(db: Database, path: str, text: str, content_hash: str):
    chunks = chunk_markdown(text)
    texts = [chunk.page_content for chunk in chunks]
    embeddings = create_embedding(texts) if texts else []

    documents = [
        {'content': text, 'embedding': embedding}
        for text, embedding in zip(texts, embeddings)
    ]

    with db.connection.transaction():
        document_id = db.insert_document(path, content_hash)
        db.insert_document_embedding(document_id=document_id, documents=documents)


def insert_documents(db: Database):
    paths = [path for folder in FOLDERS for path in glob(f'{folder}/*.md')]

    saved_hashes = db.get_document_hashes()

    for path in paths:
        text = read_file(path)
        content_hash = hash_text(text)
        if saved_hashes.get(path) != content_hash:
            insert_document(db, path, text, content_hash)

    # No files usually means the wrong working directory, so don't wipe everything.
    if paths:
        db.delete_missing_documents(paths)
