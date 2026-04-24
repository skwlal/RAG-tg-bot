import asyncio
from functools import lru_cache
from langchain_gigachat import GigaChat
from langchain_chroma import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_huggingface import HuggingFaceEmbeddings
from docling.document_converter import DocumentConverter
from config import GIGACHAT_CREDENTIALS, CHROMA_DIR

_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
_histories: dict[str, InMemoryChatMessageHistory] = {}

_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "Отвечай на вопросы только на основе предоставленного контекста.\n\nКонтекст:\n{context}"),
    MessagesPlaceholder("history"),
    ("human", "{question}"),
])


@lru_cache
def _get_llm():
    return GigaChat(credentials=GIGACHAT_CREDENTIALS, model="GigaChat", verify_ssl_certs=False)


@lru_cache
def _get_embeddings():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")


def _get_history(chat_id: str) -> InMemoryChatMessageHistory:
    if chat_id not in _histories:
        _histories[chat_id] = InMemoryChatMessageHistory()
    return _histories[chat_id]


def _extract_text(file_path: str) -> str:
    result = DocumentConverter().convert(file_path)
    return result.document.export_to_markdown()


async def ingest(file_path: str, chat_id: str):
    def _run():
        text = _extract_text(file_path)
        chunks = _splitter.create_documents([text])
        Chroma.from_documents(
            chunks,
            embedding=_get_embeddings(),
            collection_name=chat_id,
            persist_directory=CHROMA_DIR,
        )
    await asyncio.to_thread(_run)


async def ask(question: str, chat_id: str) -> str:
    def _run():
        vectorstore = Chroma(
            collection_name=chat_id,
            embedding_function=_get_embeddings(),
            persist_directory=CHROMA_DIR,
        )
        docs = vectorstore.similarity_search(question, k=3)
        context = "\n\n".join(d.page_content for d in docs)

        history = _get_history(chat_id)
        chain = _PROMPT | _get_llm() | StrOutputParser()
        answer = chain.invoke({
            "context": context,
            "question": question,
            "history": history.messages,
        })

        history.add_user_message(question)
        history.add_ai_message(answer)

        return answer

    return await asyncio.to_thread(_run)


async def reset(chat_id: str):
    def _run():
        import chromadb
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        try:
            client.delete_collection(chat_id)
        except Exception:
            pass
        _histories.pop(chat_id, None)
    await asyncio.to_thread(_run)
