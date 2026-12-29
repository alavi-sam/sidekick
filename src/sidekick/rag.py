import ollama
from sidekick.documents import chunk_markdown, read_file

EMBEDDING_MODEL = 'embeddinggemma-2:270m'


def create_embedding(documents: list[str]):
    response = ollama.embed(
        model='embeddinggemma-2:270m',
        input=documents
    )

    return response.embeddings


if __name__ == '__main__':
    text = read_file('data/documents/cabin-guide.md')
    chunks = chunk_markdown(text)
    docs = [chunk.page_content for chunk in chunks]

    print(create_embedding(docs))
