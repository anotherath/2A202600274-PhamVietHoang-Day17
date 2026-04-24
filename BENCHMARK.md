# Benchmark Report — Multi-Memory Agent

**Date:** 2026-04-24
**Total:** 10/10 passed

## Summary

| #   | Scenario                                                                                           | Category           | No-memory result                                                                                        | With-memory result                                                                                      | Pass? |
| --- | -------------------------------------------------------------------------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | ----- |
| 1   | Recall user name after 6 turns                                                                     | profile_recall     | Tên bạn là Linh. Nếu bạn có thêm thông tin nào khác muốn chia sẻ, hãy cho tôi biết nhé!                 | Tên bạn là Linh!                                                                                        | Pass  |
| 2   | Allergy conflict update                                                                            | conflict_update    | Bạn dị ứng với đậu nành. Nếu bạn cần thêm thông tin hoặc lời khuyên nào liên quan đến dị ứng, hãy ch... | Bạn dị ứng với đậu nành. Nếu bạn cần thêm thông tin hoặc lời khuyên nào liên quan đến dị ứng, hãy ch... | Pass  |
| 3   | Recall previous debug lesson                                                                       | episodic_recall    | Lần trước bạn đã giải quyết được lỗi kết nối database trong Docker bằng cách sử dụng docker service ... | Lần trước bạn đã giải quyết được lỗi kết nối database trong Docker bằng cách sử dụng docker service ... | Pass  |
| 4   | Retrieve FAQ chunk about Docker Compose                                                            | semantic_retrieval | Docker Compose là công cụ định nghĩa và chạy các ứng dụng đa container. Nó cho phép bạn cấu hình các... | Docker Compose là công cụ định nghĩa và chạy các ứng dụng đa container. Nó cho phép bạn cấu hình các... | Pass  |
| 5   | Retrieve FAQ about volume mounting                                                                 | semantic_retrieval | Để chia sẻ dữ liệu giữa host và container trong Docker, bạn có thể sử dụng volume hoặc bind mount.      |
| ... | Để chia sẻ dữ liệu giữa host và container trong Docker, bạn có thể sử dụng volume hoặc bind mount. |
| ... | Pass                                                                                               |
| 6   | Recall multiple profile facts                                                                      | profile_recall     | Tôi nhớ rằng bạn là một developer Python, bạn sống ở Hà Nội, và sở thích của bạn là đọc sách. Nếu bạ... | Tôi nhớ rằng bạn là một developer Python và bạn sống ở Hà Nội. Sở thích của bạn là đọc sách. Nếu bạn... | Pass  |
| 7   | Token budget with long conversation history                                                        | token_budget       | Hiện tại, tôi chưa biết tên của bạn. Bạn có thể cho tôi biết tên của bạn được không?                    | Tên bạn là An.                                                                                          | Pass  |
| 8   | Combined episodic and profile recall                                                               | episodic_recall    | Tên bạn là Minh, và bạn đã học cách dùng lệnh `docker logs <container_id>` để debug container Docker... | Tên bạn là Minh, và bạn đã học cách dùng lệnh `docker logs <container_id>` để debug container Docker... | Pass  |
| 9   | Location conflict update                                                                           | conflict_update    | Bạn đang sống ở Hà Nội.                                                                                 | Bạn đang sống ở Hà Nội.                                                                                 | Pass  |
| 10  | Retrieve FAQ about Docker networking                                                               | semantic_retrieval | Container trong Docker có thể giao tiếp với nhau thông qua network bridge. Khi các container nằm trê... | Container trong Docker có thể giao tiếp với nhau thông qua network bridge. Khi các container nằm trê... | Pass  |

## Test Categories Covered

- **Profile recall**: Conversations 1, 6, 7
- **Conflict update**: Conversations 2, 9
- **Episodic recall**: Conversations 3, 8
- **Semantic retrieval**: Conversations 4, 5, 10
- **Token budget**: Conversation 7

## Notes

- No-memory: Fresh state every turn, no persistence
- With-memory: Full memory stack (short-term, profile, episodic, semantic)
- Semantic tests use ChromaDB with OpenAI embeddings
- Profile conflict handling overwrites old facts with new ones
