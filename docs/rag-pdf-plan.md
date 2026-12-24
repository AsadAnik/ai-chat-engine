# RAG Document Processor & Chat Plan

**Goal:** Learn **RAG (Retrieval-Augmented Generation)** by building a **Document Processor** page (`/documents`) and backend pipeline where users can:
1. Upload documents (starting with **PDF**, extendable to `.md`, `.txt`, and images) so the backend parses, chunks, embeds, and indexes them.
2. View an **AI Summary & Insights** panel (key summary, extracted topics, and document statistics).
3. Discover **Web Enrichment & Related Internet Content** (articles, research papers, and related topics).
4. Click **Start Chatting on Document** to chat with the AI grounded in the active document (with page/chunk citations).

---

## 1. How RAG Works (High-Level)

Instead of stuffing an entire PDF into the LLM prompt (expensive and hits context limits), RAG splits the work into two pipelines:

```mermaid
flowchart LR
    subgraph Ingestion ["1. Ingestion Pipeline (On Upload)"]
        A["PDF Upload"] --> B["Extract Text (by page)"]
        B --> C["Split into Chunks"]
        C --> D["Generate Embeddings"]
        D --> E["Store in Vector DB"]
    end

    subgraph Query ["2. Query Pipeline (On Chat)"]
        Q["User Question"] --> QE["Embed Question"]
        QE --> S["Vector Similarity Search"]
        E --> S
        S --> K["Top-K Relevant Chunks"]
        K --> P["Build Prompt (Context + Question)"]
        P --> L["LLM (existing provider)"]
        L --> R["Answer + Sources"]
    end
```

---

## 2. UI Layout (`/documents` — Processor Page)

Add a new Jinja2 page route in `modules/pages_router.py` at **`/documents`** and add **Processor** to the top navbar (`Processor | Chat | Settings | Log out`).

```text
┌────────────────────────────────────────────────────────────────────────────┐
│  Active Document: [ rag_guide.pdf v ] [ Quick switch v ]   [Start Chatting]│
├────────────────────────┬──────────────────────────┬────────────────────────┤
│  LEFT COLUMN           │  MIDDLE COLUMN           │  RIGHT COLUMN          │
│  Upload & File List    │  AI Summary & Insights   │  Web Enrichment        │
│                        │                          │                        │
│  [ Drag & Drop Zone ]  │  Selected Document Card  │  Relevant Internet     │
│  + Upload Files        │  (type, pages, size,     │  Content & Articles    │
│  (PDF first; MD, TXT,  │   Peek Document)         │  - Title / domain      │
│   images later)        │                          │  - Short description   │
│                        │  Key Summary             │  - Link                │
│  Uploaded Files &      │  Key Topics (pills)      │                        │
│  Processing Status     │  Document Statistics:    │  Related Topics &      │
│  - filename, size      │  - pages, words          │  Web Sources (bullets) │
│  - Processed / %       │  - chunks, embed dims    │                        │
│  - Peek / Start Chat   │                          │                        │
│                        │  [Start Chatting]        │                        │
│  [Start Chatting]      │  [View Extracted Text]   │                        │
└────────────────────────┴──────────────────────────┴────────────────────────┘
```

### User Flow
1. User drops/uploads a file on the **left column** → status shows `Processing...` until ingestion finishes, then `Processed & Ready`.
2. Selecting a file updates the **Active Document** bar, **middle column** (AI Summary, Key Topics, Stats), and **right column** (Related Internet Content & Topics).
3. Clicking **View Extracted Text / Peek Document** opens a modal or drawer showing the parsed text per page.
4. Clicking **Start Chatting on Document** redirects to `/chat?document_id=<id>` (or starts a chat session grounded in that document's chunks).

---

## 3. Module Structure (Following `feature-module` Conventions)

Create a new feature module under `modules/document/` (or `modules/rag/`):

```text
modules/document/
├── __init__.py
├── document_models.py      # SQLAlchemy models (Document, DocumentChunk)
├── document_schemas.py     # Pydantic request/response schemas
├── document_service.py     # Business logic: upload, ingest, search, chat
├── document_controller.py  # FastAPI endpoints (auth via get_current_user)
└── utils/
    ├── pdf_parser.py       # Extract text + page numbers from PDF
    ├── chunker.py          # Split text into overlapping chunks
    └── embeddings.py       # Convert text -> vector (float list)
```

Mount the router in `modules/api_router.py` (under `/api/v1/documents`).

---

## 4. Data Model & Storage

Keep it simple and reuse PostgreSQL:

1. **`documents` table**
   - `id` (PK)
   - `user_id` (FK -> `users.id`, `ondelete="CASCADE"`, indexed)
   - `filename` (String)
   - `file_type` (String: `pdf` | `md` | `txt` | `image`)
   - `file_size_bytes` (Integer)
   - `status` (String: `processing` | `ready` | `failed`)
   - `page_count` (Integer)
   - `word_count` (Integer)
   - `chunk_count` (Integer)
   - `summary` (Text, nullable)
   - `topics` (JSON / list of strings, nullable)
   - `related_content` (JSON / list of `{title, domain, snippet, url}`, nullable)
   - `created_at` (DateTime)

2. **`document_chunks` table**
   - `id` (PK)
   - `document_id` (FK -> `documents.id`, `ondelete="CASCADE"`, indexed)
   - `page_number` (Integer)
   - `chunk_index` (Integer)
   - `content` (Text)
   - `embedding` (Vector column via **pgvector**, e.g. `Vector(384)` or `Vector(1536)`)

> **Why pgvector?** It lets you learn real vector similarity search (cosine distance) right inside your existing PostgreSQL database without adding a second database to manage.

---

## 5. Planned API Endpoints

All endpoints require authentication (`Depends(get_current_user)`):

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `POST` | `/api/v1/documents/upload` | Upload document, extract text, chunk, embed, generate summary & topics |
| `GET` | `/api/v1/documents/` | List current user's uploaded documents & processing statuses |
| `GET` | `/api/v1/documents/{document_id}` | Get document metadata, AI summary, topics, stats & related content |
| `GET` | `/api/v1/documents/{document_id}/text` | Get extracted text per page (for **View Extracted Text / Peek**) |
| `DELETE` | `/api/v1/documents/{document_id}` | Delete a document and its chunks |
| `POST` | `/api/v1/documents/{document_id}/chat` | Ask a question using RAG (returns answer + source chunks/pages) |
| `GET` | `/api/v1/documents/{document_id}/related` | Fetch or refresh related internet articles & research papers |

---

## 6. Finding Related Internet Content & Papers (Two Learning Approaches)

1. **External Paper Search (Recommended first step)**
   - Extract key topics / title / keywords from the PDF's first page or summary.
   - Query a free academic API like **arXiv API** or **Semantic Scholar API**.
   - Return title, authors, abstract, year, and link.
2. **Internal Similarity Search (Bonus)**
   - Compare the PDF's average embedding vector against other PDFs uploaded by the same user in `document_chunks`.

---

## 7. Phased Learning Roadmap

Build one small piece at a time so each RAG concept clicks:

- **Phase 1 — PDF Upload & Text Extraction**
  - Add a PDF library (e.g., `pypdf`).
  - Create `POST /documents/upload` and `GET /documents/{id}/text` to extract and store text per page, file size, page count, and word count.
- **Phase 2 — Chunking**
  - Write a simple chunker in `utils/chunker.py` (e.g., `chunk_size=500` chars, `overlap=50` chars).
  - Understand *why* overlap matters (so sentences split across boundaries don't lose meaning).
- **Phase 3 — Embeddings, Vector Storage & AI Summary**
  - Enable the `vector` extension in PostgreSQL (`pgvector` Docker image + Alembic migration).
  - Pick an embedding model (e.g., local `sentence-transformers` `all-MiniLM-L6-v2` with 384 dims, or an API embedding model).
  - Store each chunk + its embedding in `document_chunks`.
  - Use your existing LLM provider to generate **Key Summary** and **Key Topics** on upload.
- **Phase 4 — Retrieval & RAG Chat**
  - Embed the user's question.
  - Run cosine similarity search to fetch the top 3–5 matching chunks.
  - Inject those chunks into the system prompt and call your existing `ChatService` / LLM provider.
  - Return the answer **plus** the page numbers used as sources.
- **Phase 5 — Related Internet Content & Papers**
  - Use extracted topics/keywords to query a free API (**arXiv**, **Semantic Scholar**, or web search).
  - Return article/paper title, domain, snippet, and URL.
- **Phase 6 — Processor Page UI (`/documents`)**
  - Add `/documents` Jinja2 route in `modules/pages_router.py` and the `Processor` nav link.
  - Build the 3-column dark UI from the wireframe: drag & drop upload + file list, AI Summary & Insights card, and Web Enrichment panel.
  - Wire **Start Chatting on Document** to open `/chat?document_id=<id>`.

---

## 8. Open Decisions Before Starting

- **Embeddings provider:** Local free model (`sentence-transformers`, no API key needed) vs. external API embeddings?
- **Vector DB:** PostgreSQL with `pgvector` (recommended for learning SQL + vectors together) vs. in-memory cosine similarity first (zero Docker changes)?
- **Related papers source:** arXiv API (free, no key) vs. Semantic Scholar API?
