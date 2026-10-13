# 📚 Topics Covered — Job Application Tracker API

This project covers the following concepts and tools:

| Topic | What It Covers |
|---|---|
| **FastAPI** | Building REST APIs, route handlers, application lifecycle, and API documentation |
| **Project Architecture** | Organizing code into routers, services, schemas, models, database, core, and tests |
| **Python Type Hints** | Type annotations for functions, parameters, return values, and application components |
| **Pydantic** | Request/response schemas, data serialization, field constraints, and validation |
| **Pydantic Settings** | Managing application configuration and environment variables |
| **Literal & Enum Types** | Restricting application statuses to predefined valid values |
| **REST API Design** | HTTP methods, status codes, resource-oriented endpoints, and consistent responses |
| **CRUD Operations** | Creating, reading, updating, and deleting job applications |
| **SQLAlchemy ORM** | Mapping Python classes to database tables and performing database operations |
| **Async SQLAlchemy** | Asynchronous database queries, sessions, and connection management |
| **Database Modeling** | Designing `User`, `Company`, `Application`, and `InterviewStage` models with relationships |
| **Relational Databases** | Primary keys, foreign keys, constraints, relationships, and data integrity |
| **Alembic** | Managing database schema changes through version-controlled migrations |
| **Database Migrations** | Creating, applying, and rolling back schema changes |
| **Database Seeding** | Populating the database with sample companies and job applications |
| **Job Application Management** | Managing companies, roles, application details, and application histories |
| **Application Status Tracking** | Managing statuses such as `Applied`, `Interview`, `Offer`, `Rejected`, and `Withdrawn` |
| **Status Transitions** | Validating status updates and recording when an application changes status |
| **Interview Stage Management** | Recording interview stages, dates, outcomes, and related application details |
| **Notes Management** | Creating and maintaining notes associated with job applications |
| **JWT Authentication** | Generating, signing, and validating JSON Web Tokens |
| **User Registration & Login** | Implementing account creation, credential verification, and authentication workflows |
| **Password Hashing** | Securely storing passwords and verifying credentials |
| **Authorization** | Restricting users to accessing and managing only their own applications and related data |
| **Dependency Injection** | Using FastAPI's `Depends()` for authentication, database sessions, and shared dependencies |
| **Pagination** | Implementing `skip` and `limit` parameters for retrieving applications |
| **Filtering & Search** | Filtering applications by status and company and searching by role |
| **Pydantic Validators** | Enforcing input rules and validating application data |
| **Exception Handling** | Handling missing resources, invalid statuses, validation failures, and unauthorized requests |
| **Background Tasks** | Running reminder processing without unnecessarily blocking API responses |
| **Date & Time Handling** | Calculating elapsed time, tracking status-change timestamps, and evaluating reminder eligibility |
| **Reminder Generation** | Identifying applications in `Applied` status for 7 or more days and creating reminder log entries |
| **Duplicate Prevention** | Preventing repeated reminder entries for the same application and reminder period |
| **Middleware** | Processing HTTP requests and responses through custom application middleware |
| **Structured Logging** | Producing machine-readable JSON logs containing request and application event information |
| **Trace IDs** | Generating unique request identifiers to correlate logs and troubleshoot requests |
| **Observability** | Monitoring request behavior, response times, application events, and operational errors |
| **Health Checks** | Implementing `/health` and `/readiness` endpoints to monitor application health and database readiness |
| **Database Diagrams** | Visualizing tables, columns, primary keys, foreign keys, and relationships |
| **FastAPI TestClient** | Testing API endpoints through simulated HTTP requests |
| **Integration Testing** | Testing workflows involving authentication, applications, companies, and interview stages |
| **Authentication Testing** | Testing registration, login, protected routes, invalid tokens, and unauthorized access |
| **Ownership Testing** | Verifying that users cannot access or modify other users' applications |
| **Background Task Testing** | Validating reminder eligibility, triggering, and duplicate prevention |
| **Pagination & Filtering Tests** | Validating pagination, status filters, company filters, role search, and edge cases |
| **Validation Testing** | Testing invalid statuses, missing fields, incorrect formats, and expected error responses |
| **Test Coverage** | Measuring route coverage and targeting a minimum of 80% |
| **Test Database Isolation** | Managing test data and database state for reliable, repeatable test runs |
| **Code Quality & Linting** | Applying automated code-quality checks and maintaining consistent coding standards |
| **Makefile** | Automating dependency installation, linting, testing, migrations, seeding, and application startup |
| **Environment Configuration** | Separating secrets, database URLs, JWT settings, and application configuration from source code |
| **Clean Code** | Applying separation of concerns, modularity, maintainability, and readable code practices |
| **Production Readiness** | Combining authentication, authorization, migrations, logging, monitoring, validation, and automated testing |