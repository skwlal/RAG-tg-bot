# RAG Telegram Bot

Telegram-бот для работы с учебными документами. Загружайте PDF или DOCX файлы и задавайте вопросы по их содержимому — текстом или голосом. Бот использует RAG (Retrieval-Augmented Generation) для точных ответов на основе загруженных материалов.

## Возможности

- Загрузка и индексация PDF и DOCX документов
- Ответы на вопросы по содержимому документа
- Голосовые вопросы (речь распознаётся через SaluteSpeech)
- Память диалога — бот помнит контекст разговора в рамках сессии
- Сброс контекста для загрузки нового документа
- Изолированные сессии для каждого пользователя

## Стек технологий

| Компонент | Технология |
|-----------|-----------|
| Бот | aiogram 3.x |
| LLM | GigaChat API |
| Эмбеддинги | sentence-transformers (локально) |
| Векторная БД | ChromaDB |
| LLM Framework | LangChain (LCEL) |
| Парсинг документов | Docling |
| Распознавание речи | SaluteSpeech REST API |

## Структура проекта

```
rag_tg_bot/
├── bot.py              # Точка входа, регистрация команд
├── config.py           # Загрузка переменных окружения
├── requirements.txt    # Зависимости
├── .env                # Токены API (не коммитить!)
├── handlers/
│   ├── commands.py     # /start, /help, /import, /reset
│   └── chat.py         # Обработка документов, голоса, текста
└── services/
    ├── llm.py          # Ingestion и Retrieval цепочки LangChain
    └── stt.py          # Клиент SaluteSpeech
```

## Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Начать работу, показать список команд |
| `/import` | Загрузить PDF или DOCX документ |
| `/reset` | Сбросить контекст (документ + история диалога) |
| `/help` | Краткая справка |

## Как использовать

1. Отправьте `/import` и прикрепите документ (PDF или DOCX)
2. Дождитесь сообщения «Документ проиндексирован»
3. Задавайте вопросы по тексту — текстом или голосовым сообщением
4. Чтобы загрузить другой документ — сначала `/reset`, затем `/import`

## Архитектура RAG

```
Документ → Docling (парсинг) → Splitter (чанки) → ChromaDB (индекс)
                                                          ↓
Вопрос → ChromaDB (similarity search) → Контекст + История → GigaChat → Ответ
```

**Две LangChain-цепочки:**
- **Ingestion:** `DocumentConverter → RecursiveCharacterTextSplitter → Chroma.from_documents`
- **Retrieval QA (LCEL):** `ChatPromptTemplate | GigaChat | StrOutputParser`
