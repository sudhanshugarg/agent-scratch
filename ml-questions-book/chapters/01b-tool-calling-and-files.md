# Chapter 1b: Adding Tool Calling & File Handling to Your ChatGPT Clone

## The Question
You have a ChatGPT clone, but it only answers from its training data. Now users want to upload files and ask questions about them. How do you enable the LLM to search and reason over custom documents without retraining?

## Key Insight
Modern LLMs are too large to fine-tune cheaply, so we use a two-step approach:
1. **Retrieval**: Find relevant excerpts from uploaded files
2. **Augmentation**: Feed those excerpts to the LLM in the prompt

This is **RAG (Retrieval-Augmented Generation)** and **Tool Use** combined. The LLM doesn't actually search—you do. But you make it *look* like the LLM is deciding what tools to use.

---

## Architecture: Adding Tools to Your Chatbot

### Step 1: Define Available Tools
Tell the LLM what tools exist. Modern APIs (OpenAI, Anthropic) support function calling:

```python
TOOLS = [
    {
        "name": "search_documents",
        "description": "Search uploaded documents for relevant information",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (e.g., 'cost of goods sold')"
                },
                "top_k": {
                    "type": "integer",
                    "description": "Number of results to return"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "list_uploaded_files",
        "description": "List all files the user has uploaded",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "get_file_summary",
        "description": "Get a summary of a specific file",
        "input_schema": {
            "type": "object",
            "properties": {
                "file_id": {
                    "type": "string",
                    "description": "The ID of the file to summarize"
                }
            },
            "required": ["file_id"]
        }
    }
]
```

### Step 2: Agentic Loop
Create a loop where the LLM decides which tools to use:

```python
async def agentic_chat(user_id: str, user_message: str):
    """
    Conversation loop with tool use.
    """
    conversation = conv_manager.get_conversation(user_id)
    conversation.append({"role": "user", "content": user_message})

    # System prompt that explains what tools are available
    system_prompt = """You are a helpful assistant. You have access to tools:
    1. search_documents - to find information in uploaded files
    2. list_uploaded_files - to see what files are available
    3. get_file_summary - to summarize a file

    When answering questions about uploaded documents, first use search_documents
    to find relevant information. Then synthesize your answer from the results.
    """

    max_iterations = 5  # Prevent infinite loops
    iteration = 0

    while iteration < max_iterations:
        iteration += 1

        # Call LLM with tools available
        response = llm.generate(
            messages=conversation,
            system=system_prompt,
            tools=TOOLS,  # Tell LLM what tools exist
            temperature=0.7
        )

        # Check if LLM wants to use a tool
        if response.stop_reason == "tool_use":
            tool_calls = response.tool_calls  # e.g., [{"name": "search_documents", "args": {...}}]

            # Execute the tools
            tool_results = []
            for tool_call in tool_calls:
                result = await execute_tool(tool_call["name"], tool_call["args"], user_id)
                tool_results.append({
                    "tool_name": tool_call["name"],
                    "result": result
                })

            # Add tool results back to conversation
            conversation.append({
                "role": "assistant",
                "content": response.text,
                "tool_calls": tool_calls
            })
            conversation.append({
                "role": "user",
                "content": tool_results  # LLM sees the results
            })

        else:
            # LLM gave final answer (stop_reason == "end_turn")
            final_answer = response.text
            conversation.append({"role": "assistant", "content": final_answer})
            return final_answer

    raise Exception("Tool use loop exceeded max iterations")
```

### Step 3: Implement Tool Handlers

#### Tool 1: Search Documents (The Core Magic)

```python
async def search_documents(query: str, top_k: int = 5, user_id: str = None) -> list:
    """
    Find relevant excerpts from user's uploaded documents.
    """
    # Get user's documents
    docs = await db.get_user_documents(user_id)

    if not docs:
        return [{"content": "No documents uploaded yet", "file_id": None}]

    # Retrieve relevant chunks
    results = []
    for doc in docs:
        # Search doc's embedded chunks
        chunks = vector_db.similarity_search(
            query=query,
            index_name=f"user_{user_id}_{doc.file_id}",
            top_k=top_k // len(docs)  # Divide budget across files
        )
        results.extend(chunks)

    # Sort by relevance and return top K
    results = sorted(results, key=lambda x: x["score"], reverse=True)[:top_k]

    return [
        {
            "content": r["text"],
            "file_id": r["file_id"],
            "score": r["score"],
            "page": r.get("page", None)
        }
        for r in results
    ]

async def execute_tool(tool_name: str, args: dict, user_id: str):
    """Route tool execution."""
    if tool_name == "search_documents":
        return await search_documents(args["query"], args.get("top_k", 5), user_id)
    elif tool_name == "list_uploaded_files":
        return await db.get_user_documents(user_id)
    elif tool_name == "get_file_summary":
        return await get_file_summary(args["file_id"], user_id)
```

---

## File Upload & Indexing Pipeline

### Step 1: Handle File Upload

```python
@app.post("/api/upload")
async def upload_file(user_id: str, file: UploadFile):
    """
    User uploads a document. We need to:
    1. Store it
    2. Extract text
    3. Chunk it
    4. Embed chunks
    5. Index for search
    """
    # Save file
    file_path = f"/tmp/{user_id}/{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Extract text (depends on file type)
    if file.filename.endswith(".pdf"):
        text = extract_pdf(file_path)
    elif file.filename.endswith(".txt"):
        text = open(file_path).read()
    elif file.filename.endswith(".docx"):
        text = extract_docx(file_path)
    else:
        raise ValueError("Unsupported file type")

    # Store file metadata
    file_id = await db.store_file(user_id, file.filename, file_path)

    # Process in background
    await process_and_index_document.defer(file_id, user_id, text)

    return {"file_id": file_id, "status": "Processing..."}
```

### Step 2: Chunk Large Documents

```python
def chunk_document(text: str, chunk_size: int = 500, overlap: int = 100) -> list:
    """
    Split large documents into overlapping chunks.

    Why overlapping? A concept might span chunk boundaries. Overlap ensures
    we don't lose context at chunk edges.
    """
    chunks = []
    tokens = text.split()  # Simple tokenization

    i = 0
    while i < len(tokens):
        chunk_tokens = tokens[i:i + chunk_size]
        chunk_text = " ".join(chunk_tokens)

        chunks.append({
            "text": chunk_text,
            "start_idx": i,
            "end_idx": i + chunk_size
        })

        i += (chunk_size - overlap)  # Slide window with overlap

    return chunks
```

### Step 3: Embed & Index Chunks

```python
async def process_and_index_document(file_id: str, user_id: str, text: str):
    """
    Background task: chunk, embed, and index document.
    """
    # Chunk the document
    chunks = chunk_document(text, chunk_size=500, overlap=100)

    # Embed each chunk
    embeddings = []
    for chunk in chunks:
        embedding = await embedding_model.embed(chunk["text"])  # OpenAI, Hugging Face, etc.
        embeddings.append({
            "text": chunk["text"],
            "embedding": embedding,
            "file_id": file_id,
            "page": chunk.get("page", None)
        })

    # Store in vector database
    # Options: Pinecone, Weaviate, Milvus, Qdrant, or simple Faiss locally
    vector_db.upsert(
        index_name=f"user_{user_id}_{file_id}",
        vectors=embeddings
    )

    # Update file status
    await db.update_file_status(file_id, "indexed")
```

### Step 4: Semantic Search

```python
def similarity_search(query: str, index_name: str, top_k: int = 5):
    """
    Find most relevant chunks using vector similarity.
    """
    # Embed the query with the same model as chunks
    query_embedding = embedding_model.embed(query)

    # Search vector database
    results = vector_db.search(
        vector=query_embedding,
        index=index_name,
        top_k=top_k
    )

    return results  # Returns [{"text": "...", "score": 0.92}, ...]
```

---

## Complete Flow: User Asks Question About Uploaded File

```
User: "What are the quarterly revenues mentioned in the file?"
  ↓
1. Save to conversation history
  ↓
2. Call LLM with tools and conversation
  ↓
3. LLM decides: "I need to search documents"
   - Returns tool_call: search_documents(query="quarterly revenues")
  ↓
4. Execute search_documents(query):
   - Embed query: "quarterly revenues" → [0.12, 0.45, ..., 0.78]
   - Search vector DB for similar chunks
   - Return top 5 chunks with revenue info
  ↓
5. Add results to conversation:
   - Assistant saw: "Found: [chunk1], [chunk2], [chunk3]..."
  ↓
6. Call LLM again with search results in context
  ↓
7. LLM generates final answer:
   "Based on the documents, Q1: $2.3M, Q2: $2.8M, ..."
  ↓
8. Return to user

Result: LLM answered about *your* documents, not just training data!
```

---

## Implementation Challenges & Solutions

### Challenge 1: Context Length
**Problem**: Your document is 100 pages. You can't fit it all in the LLM prompt.

**Solution**: Vector search returns only relevant chunks. For an 8K token context window:
- System prompt: 500 tokens
- Conversation history: 2000 tokens
- Retrieved chunks: 5000 tokens
- Room for response: 500 tokens

This is why vector search is crucial.

### Challenge 2: Retrieval Quality
**Problem**: Search returns irrelevant chunks, leading to hallucinations.

**Solutions:**
1. **Better chunking**: Don't split mid-sentence. Use semantic boundaries
2. **Hybrid search**: Combine vector search (semantic) + keyword search (exact matches)
3. **Reranking**: Use a second model to rank retrieved chunks
4. **Query expansion**: If initial query is vague, expand it ("Q1 2024 revenue", "quarterly report revenue", "first quarter earnings")

```python
def hybrid_search(query: str, index_name: str, top_k: int = 5):
    """Combine semantic and keyword search."""
    # Vector search (semantic similarity)
    vector_results = vector_db.search(
        embedding_model.embed(query),
        index_name,
        top_k=top_k * 2  # Get more to rerank
    )

    # Keyword search (exact matches)
    keyword_results = keyword_index.search(query, top_k=top_k * 2)

    # Combine and rerank
    combined = vector_results + keyword_results
    reranked = reranker.rank(combined, query, top_k=top_k)

    return reranked
```

### Challenge 3: File Format Handling
**Problem**: Users upload PDFs, Word docs, images, etc.

```python
async def extract_text(file_path: str) -> str:
    """Extract text from various formats."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        import PyPDF2
        with open(file_path, "rb") as f:
            text = "".join(
                page.extract_text()
                for page in PyPDF2.PdfReader(f).pages
            )
        return text

    elif ext == ".docx":
        from docx import Document
        doc = Document(file_path)
        text = "\n".join(p.text for p in doc.paragraphs)
        return text

    elif ext == ".txt":
        return open(file_path).read()

    elif ext in [".png", ".jpg", ".jpeg"]:
        # OCR or vision: extract text from image
        from PIL import Image
        import pytesseract
        img = Image.open(file_path)
        text = pytesseract.image_to_string(img)
        return text

    else:
        raise ValueError(f"Unsupported format: {ext}")
```

### Challenge 4: Cost & Performance
**Problem**: Embedding every chunk costs money and takes time.

**Solutions:**
1. **Batch processing**: Process 100 chunks at once, not one at a time
2. **Cheaper embeddings**: Use lightweight models (e.g., `all-MiniLM-L6-v2` vs `ada`)
3. **Local embeddings**: Run embedding model locally, avoid API calls
4. **Incremental updates**: Only re-embed modified chunks, not entire document

### Challenge 5: Privacy & Data Storage
**Problem**: You're storing user documents. GDPR, compliance concerns.

**Solutions:**
1. **Encryption at rest**: Encrypt files in storage
2. **Encryption in transit**: HTTPS/TLS for uploads
3. **Right to delete**: Automatically delete documents after X days
4. **Audit logs**: Track who accessed what documents
5. **Separate storage**: Keep documents separate from embeddings

---

## Technology Stack Choices

| Component | Options | Trade-offs |
|-----------|---------|-----------|
| **Embedding Model** | OpenAI `ada` / HuggingFace `all-MiniLM-L6-v2` / Cohere | Cost/latency vs quality |
| **Vector DB** | Pinecone / Weaviate / Milvus / Qdrant / Faiss | Managed vs self-hosted, cost vs control |
| **File Storage** | Local disk / S3 / GCS / Azure Blob | Cost vs simplicity vs scalability |
| **Text Extraction** | PyPDF2 / pdfplumber / Unstructured.io | Accuracy and format support |
| **Chunking Strategy** | Fixed size / Semantic / Recursive / Language-aware | Speed vs quality |

---

## Updated Architecture Diagram

```
┌─────────────────┐
│   Web UI        │
└────────┬────────┘
         │ HTTP/WebSocket
┌────────▼──────────────────────────────┐
│        FastAPI Backend                 │
│  ├─ Chat Endpoint (with tools)         │
│  ├─ Upload Endpoint                    │
│  ├─ Tool Executor                      │
│  │  ├─ search_documents ────────┐     │
│  │  ├─ list_uploaded_files      │     │
│  │  └─ get_file_summary         │     │
│  └─ Conversation Manager       │     │
└────────┬────────────────────────┼─────┘
         │                        │
    ┌────▼────┐      ┌───────────▼──────────┐
    │   LLM   │      │  Vector DB (Search)  │
    │Provider │      │  ├─ Embeddings       │
    │(OpenAI) │      │  ├─ Similarity search│
    └─────────┘      │  └─ Reranking        │
                     └──────────────────────┘

     Database (PostgreSQL)
     ├─ Users
     ├─ Conversations
     ├─ Documents metadata
     └─ Upload logs

     File Storage (S3)
     └─ User uploaded documents

     Embedding Cache (Redis)
     └─ Query → Embedding mappings
```

---

## Implementation Checklist

From your ChatGPT clone (Chapter 1), now add:

- [ ] Define tool schemas (search_documents, list_files, summarize)
- [ ] Implement agentic loop (while tool_calls...)
- [ ] Build file upload endpoint
- [ ] Implement text extraction for PDF/DOCX/TXT/Images
- [ ] Create document chunking pipeline
- [ ] Set up vector database (Pinecone/Weaviate/etc)
- [ ] Implement embedding service
- [ ] Build similarity search
- [ ] Add tool execution handlers
- [ ] Test tool calling with mock documents
- [ ] Set up file storage (S3 or local)
- [ ] Add conversation history with tool results
- [ ] Implement error handling (failed searches, bad files)
- [ ] Add file deletion and cleanup
- [ ] Monitor costs (embedding + vector DB queries)
- [ ] Deploy and test end-to-end

---

## Example: Complete User Conversation

```
User: "I uploaded a quarterly report. What was the profit margin?"

Agent: Thinking... I should search the documents.
Tool Call: search_documents("profit margin quarterly")

Tool Result:
  [Chunk 1] "Q2 2024: Gross profit $4.2M on revenue $10.5M = 40% margin"
  [Chunk 2] "Operating profit was $2.1M after expenses of $2.1M"
  [Chunk 3] "Net profit margin of 18% in Q2, down from 22% in Q1"

Agent Response:
"Based on your quarterly report:
- Q2 Gross profit margin: 40%
- Q2 Net profit margin: 18% (down from 22% in Q1)
- Operating profit: $2.1M

The margin declined due to increased operational expenses."

User: "Why did expenses increase?"

Agent: Thinking... I need more specific information from the document.
Tool Call: search_documents("operating expenses increase reasons")

Tool Result:
  [Chunk 4] "Increased R&D spending by $500K for new product development..."
  [Chunk 5] "Marketing expenses up 25% due to new campaign launch..."

Agent Response:
"According to the report, the increase in expenses was driven by:
1. R&D spending increased by $500K for new product development
2. Marketing expenses increased 25% due to a new campaign launch
3. Additional hiring costs..."
```

---

## What You've Learned

✅ LLMs can't search—but you can pretend they can via tools
✅ Tool calling is a loop: LLM → Tool execution → Results → LLM
✅ Vector search is the key to handling large documents
✅ Chunking and embedding strategy matters more than model size
✅ You can build sophisticated document Q&A without fine-tuning
✅ This pattern (RAG) works for any external data source

---

## Next Questions to Explore
1. How do you handle multi-document reasoning (compare across files)?
2. How do you make the LLM more truthful about sources (citations)?
3. How do you add streaming to tool calls (real-time search results)?
4. How do you optimize embedding costs for large document bases?
5. How do you build follow-up question handling (context-aware searches)?
