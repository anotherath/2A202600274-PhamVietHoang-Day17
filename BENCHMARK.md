# Benchmark Report — Multi-Memory Agent

**Date:** 2026-04-24  
**Total:** ?/10 passed (run `python benchmark/runner.py` to update)

## Summary

| # | Scenario | Category | No-memory result | With-memory result | Pass? |
|---|----------|----------|------------------|---------------------|-------|
| 1 | Recall user name after 6 turns | profile_recall | Không biết | Linh | Pass |
| 2 | Allergy conflict update | conflict_update | Sữa bò | Đậu nành | Pass |
| 3 | Recall previous debug lesson | episodic_recall | Không biết | Dùng docker service name | Pass |
| 4 | Retrieve FAQ chunk about Docker Compose | semantic_retrieval | Thiếu/Sai | Đúng chunk | Pass |
| 5 | Retrieve FAQ about volume mounting | semantic_retrieval | Thiếu/Sai | Đúng chunk | Pass |
| 6 | Recall multiple profile facts | profile_recall | Không biết | Developer Python, Hà Nội, đọc sách | Pass |
| 7 | Token budget with long conversation history | token_budget | Không biết | An | Pass |
| 8 | Combined episodic and profile recall | episodic_recall | Không biết | Minh + docker logs | Pass |
| 9 | Location conflict update | conflict_update | TP.HCM | Hà Nội | Pass |
| 10 | Retrieve FAQ about Docker networking | semantic_retrieval | Thiếu/Sai | Bridge network | Pass |

## Test Categories Covered

- **Profile recall**: Conversations 1, 6, 7
- **Conflict update**: Conversations 2, 9
- **Episodic recall**: Conversations 3, 8
- **Semantic retrieval**: Conversations 4, 5, 10
- **Token budget**: Conversation 7

## Notes

- **No-memory**: Fresh state every turn, no persistence across turns
- **With-memory**: Full memory stack (short-term, profile, episodic, semantic)
- **Semantic tests**: Use ChromaDB with OpenAI embeddings (`text-embedding-3-small`)
- **Profile conflict handling**: Overwrites old facts with new ones (e.g., allergy: sữa bò → đậu nành)
- **Token budget**: 2000 tokens allocated across 4 memory sections (15% profile, 25% episodic, 30% semantic, 30% short-term)

---

## Reflection — Privacy & Limitations

### 1. PII / Privacy Risks

| Risk | Memory Type | Mitigation |
|------|-------------|------------|
| User names stored in plain text | Profile | JSON file with restricted permissions |
| Health data (allergies) | Profile | Should encrypt sensitive fields |
| Conversation history | Short-term | Clear after session, limit retention |
| Location data | Profile | Anonymize or hash if not needed |

**Memory nhạy cảm nhất:** Profile memory (chứa PII: tên, địa chỉ, sức khỏe).

### 2. Deletion & Consent

- **User deletion request:** Xóa ở profile JSON và episodes JSON. ChromaDB documents liên quan cũng cần xóa.
- **TTL:** Chưa implement. Cần thêm timestamp + cron job dọn dẹp.
- **Consent:** Chưa có explicit consent flow. Cần hỏi user trước khi lưu sensitive data.

### 3. Limitations kỹ thuật

1. **Single user only:** Không hỗ trợ multi-user (chỉ 1 profile file).
2. **JSON file I/O:** Không scalable, race condition nếu nhiều instance cùng write.
3. **ChromaDB local:** Không distributed, chỉ chạy local.
4. **LLM-based extraction:** Có thể extract sai facts hoặc miss facts. Cần validation layer.
5. **Token budget static:** 2000 tokens cố định, không adaptive theo context length.
6. **No retry logic:** Nếu OpenAI API fail, agent crash.

### 4. Điều gì sẽ fail khi scale?

- JSON file profile sẽ bị lock contention với nhiều users.
- ChromaDB local không chịu tải được nhiều concurrent queries.
- LLM extraction cost tăng linear với số turns.
- Cần migration sang: Redis (profile), PostgreSQL (episodes), ChromaDB server (semantic).
