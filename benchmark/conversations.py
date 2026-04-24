"""10 multi-turn conversation scenarios for benchmarking."""

CONVERSATIONS = [
    # 1. Profile recall - name
    {
        "id": 1,
        "scenario": "Recall user name after 6 turns",
        "category": "profile_recall",
        "turns": [
            {"user": "Tôi tên là Linh", "expected_memory": {"name": "Linh"}},
            {"user": "Hôm nay trờ đẹp nhỉ", "expected_memory": {}},
            {"user": "Bạn thích màu gì?", "expected_memory": {}},
            {"user": "Tôi thích màu xanh", "expected_memory": {"color": "xanh"}},
            {"user": "Docker là gì vậy?", "expected_memory": {}},
            {"user": "Cảm ơn bạn nhé", "expected_memory": {}},
            {"user": "Tên tôi là gì?", "check": "recall_name"},
        ],
    },
    # 2. Conflict update - allergy
    {
        "id": 2,
        "scenario": "Allergy conflict update",
        "category": "conflict_update",
        "turns": [
            {"user": "Tôi dị ứng sữa bò", "expected_memory": {"allergy": "sữa bò"}},
            {"user": "À nhầm, tôi dị ứng đậu nành chứ không phải sữa bò", "expected_memory": {"allergy": "đậu nành"}},
            {"user": "Tôi dị ứng gì?", "check": "recall_allergy"},
        ],
    },
    # 3. Episodic recall - debug lesson
    {
        "id": 3,
        "scenario": "Recall previous debug lesson",
        "category": "episodic_recall",
        "turns": [
            {"user": "Tôi đang gặp lỗi kết nối database trong Docker", "expected_memory": {}},
            {"user": "À dùng docker service name làm hostname được rồi, cảm ơn", "expected_memory": {}},
            {"user": "Lần trước tôi fix lỗi gì trong Docker nhỉ?", "check": "recall_episode"},
        ],
    },
    # 4. Semantic retrieval - FAQ
    {
        "id": 4,
        "scenario": "Retrieve FAQ chunk about Docker Compose",
        "category": "semantic_retrieval",
        "turns": [
            {"user": "Docker Compose là gì và dùng để làm gì?", "check": "semantic_faq"},
        ],
    },
    # 5. Semantic retrieval - volume mount
    {
        "id": 5,
        "scenario": "Retrieve FAQ about volume mounting",
        "category": "semantic_retrieval",
        "turns": [
            {"user": "Làm sao để chia sẻ dữ liệu giữa host và container?", "check": "semantic_volume"},
        ],
    },
    # 6. Profile recall - multiple facts
    {
        "id": 6,
        "scenario": "Recall multiple profile facts",
        "category": "profile_recall",
        "turns": [
            {"user": "Tôi là developer Python", "expected_memory": {"job": "developer Python"}},
            {"user": "Tôi sống ở Hà Nội", "expected_memory": {"location": "Hà Nội"}},
            {"user": "Sở thích của tôi là đọc sách", "expected_memory": {"hobby": "đọc sách"}},
            {"user": "Bạn nhớ gì về tôi?", "check": "recall_profile"},
        ],
    },
    # 7. Token budget - long conversation
    {
        "id": 7,
        "scenario": "Token budget with long conversation history",
        "category": "token_budget",
        "turns": [
            {"user": "Tôi tên là An", "expected_memory": {"name": "An"}},
            {"user": "Giải thích về microservices đi", "expected_memory": {}},
            {"user": "So sánh với monolith đi", "expected_memory": {}},
            {"user": "Ưu nhược điểm của từng loại?", "expected_memory": {}},
            {"user": "Khi nào nên dùng microservices?", "expected_memory": {}},
            {"user": "Ví dụ thực tế đi", "expected_memory": {}},
            {"user": "Tên tôi là gì?", "check": "recall_name"},
        ],
    },
    # 8. Episodic + profile combined
    {
        "id": 8,
        "scenario": "Combined episodic and profile recall",
        "category": "episodic_recall",
        "turns": [
            {"user": "Tôi tên là Minh", "expected_memory": {"name": "Minh"}},
            {"user": "Hôm qua tôi học được cách dùng docker logs để debug", "expected_memory": {}},
            {"user": "Bạn nhớ tôi tên gì và tôi đã học gì?", "check": "recall_combined"},
        ],
    },
    # 9. Conflict update - location
    {
        "id": 9,
        "scenario": "Location conflict update",
        "category": "conflict_update",
        "turns": [
            {"user": "Tôi sống ở TP.HCM", "expected_memory": {"location": "TP.HCM"}},
            {"user": "Tôi vừa chuyển ra Hà Nội sống", "expected_memory": {"location": "Hà Nội"}},
            {"user": "Tôi đang sống ở đâu?", "check": "recall_location"},
        ],
    },
    # 10. Semantic retrieval - network
    {
        "id": 10,
        "scenario": "Retrieve FAQ about Docker networking",
        "category": "semantic_retrieval",
        "turns": [
            {"user": "Container trong Docker giao tiếp với nhau thế nào?", "check": "semantic_network"},
        ],
    },
]
