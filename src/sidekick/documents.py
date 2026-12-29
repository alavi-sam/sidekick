from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter


HEADERS_TO_SPLIT = [('#', 'heading1'), ('##', 'heading2'), ('###', 'heading3')]


def read_file(path: str):
    with open(path, encoding='utf-8') as f:
        return f.read()


def chunk_markdown(text: str, headings: tuple = HEADERS_TO_SPLIT):
    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headings)
    recursive_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=150
    )
    documents = splitter.split_text(text)
    return recursive_splitter.split_documents(documents=documents)