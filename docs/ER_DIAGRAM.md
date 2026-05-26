# Database ER Diagram

## Entity Relationship Diagram (Mermaid)

```mermaid
erDiagram
    USERS ||--o{ CHAT_SESSIONS : has
    USERS ||--o{ LEAVE_BALANCES : has
    CHAT_SESSIONS ||--o{ CHAT_MESSAGES : contains
    USERS {
        int id PK
        string email UK
        string full_name
        string hashed_password
        string employee_id UK
        string department
        enum role
        string preferred_language
        boolean is_active
        datetime created_at
    }
    FAQS {
        int id PK
        string question
        text answer
        enum category
        string tags
        json embedding
        string language
        boolean is_active
        datetime created_at
        datetime updated_at
    }
    CHAT_SESSIONS {
        int id PK
        int user_id FK
        string title
        string language
        datetime created_at
        datetime updated_at
    }
    CHAT_MESSAGES {
        int id PK
        int session_id FK
        enum role
        text content
        text sources
        datetime created_at
    }
    LEAVE_BALANCES {
        int id PK
        int user_id FK
        string leave_type
        float total_days
        float used_days
        int year
        datetime updated_at
    }
```

## Tables Summary

| Table | Description |
|-------|-------------|
| `users` | Employees and HR admins with JWT auth |
| `faqs` | HR knowledge base with optional vector embeddings |
| `chat_sessions` | Conversation threads per user |
| `chat_messages` | Individual messages (user/assistant) |
| `leave_balances` | Per-employee leave balances by type |

## Relationships

- **users → chat_sessions**: One user has many chat sessions (1:N)
- **chat_sessions → chat_messages**: One session has many messages (1:N)
- **users → leave_balances**: One user has many leave balance records (1:N)
- **faqs**: Standalone knowledge base (no FK to users)
