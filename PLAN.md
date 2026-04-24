# Plan — Lab #17: Build Multi-Memory Agent với LangGraph

## Tóm tắt yêu cầu
Xây dựng một Multi-Memory Agent sử dụng LangGraph với đầy đủ 4 loại memory, state/router, save/update memory, benchmark 10 multi-turn conversations, và reflection về privacy/limitations.

## Môi trường
- Python virtual environment (`.venv`) trong thư mục `lab17/`
- Tất cả dependencies cài trong `.venv`

---

## Công nghệ sử dụng

| Thành phần | Công nghệ | Lý do |
|------------|-----------|-------|
| LangGraph | `langgraph` | State graph, router, nodes |
| LLM | `langchain-openai` | GPT-4o-mini (rẻ, nhanh, đủ cho lab) |
| Short-term memory | Python `deque` (sliding window) | Đơn giản, không cần external DB |
| Long-term profile | JSON file (`profiles.json`) | KV store đơn giản, dễ inspect |
| Episodic memory | JSON file (`episodes.json`) | Append list, dễ quản lý |
| Semantic memory | ChromaDB (`chromadb`) | Vector search, dễ setup local |
| Token counting | `tiktoken` | Chính xác hơn word count |
| Data format | JSON | Dễ đọc, dễ debug |

---

## Checklist tiến độ

### Phase 1: Setup & Cài đặt môi trường
- [x] Tạo `.venv` trong `lab17/`
- [x] Cài `langgraph`, `langchain-openai`, `tiktoken` vào `.venv`
- [x] Cài `langgraph`, `langchain-openai`, `tiktoken`, `python-dotenv` vào `.venv`
- [x] Semantic memory dùng keyword search (rubric chấp nhận fallback, tránh dependency nặng)
- [x] Tạo cấu trúc thư mục project
- [x] Tạo file `.env` template cho API key

### Phase 2: Core Memory Stack (4 backends)
- [x] **Short-term memory**: `ShortTermMemory` class — `deque` với max turns
- [x] **Long-term profile**: `ProfileMemory` class — JSON KV, update facts
- [x] **Episodic memory**: `EpisodicMemory` class — JSON list, ghi episodes
- [x] **Semantic memory**: `SemanticMemory` class — ChromaDB, ingest FAQ/docs, retrieve

### Phase 3: LangGraph State & Router
- [x] Định nghĩa `MemoryState` (TypedDict)
- [x] Node `retrieve_memory(state)` — gom memory từ 4 backends
- [x] Node `call_llm(state)` — gọi LLM với prompt đã inject memory
- [x] Node `save_memory(state)` — lưu/update memory sau mỗi turn
- [x] Router/conditional edges (nếu cần)
- [x] Prompt template với 4 sections: profile, episodic, semantic, recent
- [x] Token budget + trim logic

### Phase 4: Save/Update & Conflict Handling
- [x] LLM-based extraction: trích xuất facts từ user message
- [x] Update profile: overwrite fact cũ bằng fact mới (conflict resolution)
- [x] Save episode: khi có outcome/task hoàn tất
- [x] Test case bắt buộc: dị ứng sữa bò → đậu nành

### Phase 5: Benchmark (10 Multi-Turn Conversations)
- [x] Viết 10 conversation scripts (multi-turn, không phải 1 câu rồi rồi)
- [x] Chạy benchmark: `no-memory` vs `with-memory`
- [x] Ghi kết quả vào `BENCHMARK.md`
- [x] Bao phủ 5 nhóm test: profile recall, conflict update, episodic recall, semantic retrieval, token budget

### Phase 6: Reflection & Privacy
- [x] Viết reflection về PII risks
- [x] Nêu memory nhạy cảm nhất
- [x] Đề cập deletion, TTL, consent
- [x] Nêu limitation kỹ thuật

### Phase 7: Polish & Test
- [ ] Chạy toàn bộ benchmark, đảm bảo pass
- [ ] Review code style, comments
- [ ] Kiểm tra red flags

---

## Cấu trúc thư mục dự kiến

```
lab17/
├── .venv/                   # Virtual environment
├── main.py                  # Entry point, demo agent
├── agent/
│   ├── __init__.py
│   ├── state.py             # MemoryState TypedDict
│   ├── graph.py             # LangGraph build
│   ├── nodes.py             # retrieve_memory, call_llm, save_memory
│   └── prompts.py           # Prompt templates
├── memory/
│   ├── __init__.py
│   ├── short_term.py        # deque sliding window
│   ├── profile.py           # JSON KV store
│   ├── episodic.py          # JSON list store
│   └── semantic.py          # ChromaDB wrapper
├── data/
│   ├── faq.txt              # Sample docs cho semantic retrieval
│   ├── profiles.json        # User profiles (auto-generated)
│   └── episodes.json        # Episodes (auto-generated)
├── benchmark/
│   ├── __init__.py
│   ├── conversations.py     # 10 conversation definitions
│   └── runner.py            # Benchmark runner
├── BENCHMARK.md             # Kết quả benchmark
├── PLAN.md                  # File này
├── requirements.txt
└── .env                     # OPENAI_API_KEY
```

---

## Trade-offs đã cân nhắc

| Quyết định | Lý do |
|------------|-------|
| JSON thay vì Redis | Đơn giản, không cần chạy service, đủ cho lab |
| ChromaDB local thay vì FAISS | Chroma dễ hơn cho ingest/retrieve, có persistence |
| GPT-4o-mini | Rẻ, nhanh, đủ khả năng extraction + generation |
| Skeleton LangGraph | Đủ điểm, dễ debug hơn full LangGraph phức tạp |
| 1 user profile duy nhất | Lab không yêu cầu multi-user, giảm phức tạp |

---

## Timeline ước tính (2 giờ)

| Phase | Thờ gian |
|-------|----------|
| Phase 1: Setup | 10 min |
| Phase 2: Memory Stack | 30 min |
| Phase 3: LangGraph | 30 min |
| Phase 4: Save/Update | 15 min |
| Phase 5: Benchmark | 20 min |
| Phase 6: Reflection | 10 min |
| Phase 7: Polish | 5 min |
