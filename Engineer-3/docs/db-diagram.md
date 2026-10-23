# Database Schema

```mermaid
erDiagram
    users ||--o{ applications : "owns"
    companies ||--o{ applications : "has"
    applications ||--o{ interview_stages : "has"
    applications ||--o{ reminder_logs : "has"

    users {
        int id PK
        string email UK
        string hashed_password
        datetime created_at
    }
    companies {
        int id PK
        string name UK
        string website
    }
    applications {
        int id PK
        int user_id FK
        int company_id FK
        string role
        string job_url
        string status
        text notes
        datetime created_at
        datetime updated_at
        datetime status_changed_at
    }
    interview_stages {
        int id PK
        int application_id FK
        string stage_name
        datetime scheduled_at
        string outcome
        text details
    }
    reminder_logs {
        int id PK
        int application_id FK
        string company_name
        string role
        string status
        int reminder_period
        datetime reminded_at
    }
```

`reminder_logs` has a unique constraint on `(application_id, reminder_period)`.
Deleting a user deletes their applications, and deleting an application deletes its stages and reminders.
Companies cannot be deleted while applications reference them.