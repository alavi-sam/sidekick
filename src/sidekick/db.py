import psycopg
from psycopg.types.json import Jsonb
from dotenv import load_dotenv
import os

load_dotenv()


class Database:
    def __init__(self):
        self.connection = psycopg.connect(
            host='localhost',
            port=5433,
            dbname=os.environ['POSTGRES_DB'],
            user=os.environ['POSTGRES_USER'],
            password=os.environ['POSTGRES_PASSWORD'],
            autocommit=True,
        )

    def create_conversation(self):
        row = self.connection.execute(
            "INSERT INTO conversations DEFAULT VALUES RETURNING id"
        ).fetchone()

        return row[0]

    def save_message(
        self, conversation_id: int, role: str, content: str, tool_calls: str, tool_name: str
    ) -> None:
        self.connection.execute(
            """
            INSERT INTO messages (conversation_id, role, content, tool_calls, tool_name)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (conversation_id, role, content, Jsonb(tool_calls) if tool_calls else None, tool_name),
        )

    def update_conversation_title(self, conversation_id: str, title: str):
        self.connection.execute(
            "UPDATE conversations SET title = %s WHERE id = %s", (title, conversation_id)
        )

    def get_document_hashes(self) -> dict[str, str | None]:
        rows = self.connection.execute("SELECT source, content_hash FROM documents")

        return dict(rows.fetchall())

    def insert_document(self, source: str, content_hash: str) -> int:
        row = self.connection.execute(
            """
            INSERT INTO documents (source, content_hash) VALUES (%s, %s)
            ON CONFLICT (source) DO UPDATE SET content_hash = EXCLUDED.content_hash
            RETURNING id
            """
            , (source, content_hash)
        )

        return row.fetchone()[0]

    def delete_missing_documents(self, sources: list[str]) -> None:
        """Delete every document whose source is not in the list, along with its chunks."""
        self.connection.execute(
            "DELETE FROM documents WHERE source <> ALL(%s)", (sources,)
        )

    def insert_document_embedding(self, document_id: int, documents: list[dict]):
        with self.connection.transaction():
            for pos, chunk in enumerate(documents):
                self.connection.execute(
                    """
                    INSERT INTO document_chunks (document_id, content, embedding, position)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (document_id, position)
                    DO UPDATE

                    SET embedding = EXCLUDED.embedding, content = EXCLUDED.content
                    """,
                    (document_id, chunk['content'], chunk['embedding'], pos)
                )

            self.connection.execute(
                "DELETE FROM document_chunks WHERE document_id = %s AND position >= %s",
                (document_id, len(documents)),
            )

    def find_similar_docs(self, embedding: list, limit=5):
        result = self.connection.execute(
            """
            SELECT d.source, dc.content, dc.embedding <=> %s::vector as distance 
            FROM document_chunks dc
            JOIN documents as d 
            ON d.id = dc.document_id
            ORDER BY distance asc
            LIMIT %s
            """,
            (embedding, limit)
        )

        return result.fetchall()