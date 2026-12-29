import ollama
from sidekick.documents import chunk_markdown, read_file

EMBEDDING_MODEL = 'embeddinggemma-2:270m'


def create_embedding(documents: list[str]):
    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=documents
    )

    return response.embeddings
