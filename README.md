# 📝 Job Application Tracker API

This repository contains the **Job Application Tracker API project** for the internship.

## 📂 Repository Structure

| Path | Description |
| --------------------------- | ------------------------------------------------------------------------------------ |
| `docs/problem-statement.md` | Contains the complete problem statement and project requirements. |
| `docs/topics-covered.md` | Lists the concepts, tools, and engineering practices covered in the project. |
| `engineer-2/` | Workspace for **Engineer 2** to implement the project according to the requirements. |
| `engineer-3/` | Workspace for **Engineer 3** to implement the project according to the requirements. |

## 🎯 Project

Build a production-ready Job Application Tracker API that supports:

- User registration and login using JWT authentication
- Create, retrieve, update, and delete job applications
- Manage companies and job roles
- Track application statuses and status-change timestamps
- Record interview stages and application notes
- View application history with pagination
- Filter applications by status and company
- Search applications by role
- Generate reminder log entries for applications in `Applied` status for 7 or more days
- Prevent duplicate reminders for the same application and reminder period
- Restrict users to accessing and managing only their own applications
- Store and manage data using an asynchronous SQLAlchemy database layer
- Manage database schema changes using Alembic migrations
- Log requests using structured JSON logs and trace IDs
- Monitor application health and database readiness
- Validate API behavior through integration tests

Each engineer will work independently in their assigned folder while following the requirements and topics provided in the `docs/` folder.

## 📁 Structure

```text
.
├── docs/
│   ├── problem-statement.md
│   └── topics-covered.md
│
├── engineer-2/
└── engineer-3/
```