# 📝 Problem Statement — Job Application Tracker API

Build a **production-ready Job Application Tracker API** that allows users to **track job applications, manage companies and roles, monitor application statuses, record interview stages, and maintain notes** with JWT authentication, filtering, and comprehensive observability.

The application must use FastAPI, an asynchronous database layer, and a modular project architecture.

## Must Include

- **FastAPI — Project Structure**

  - Organize the project into the following modules:
    - `routers`
    - `services`
    - `schemas`
    - `models`
    - `db`
    - `core`
    - `tests`
  - Follow a modular and maintainable architecture
  - Use dependency injection for shared resources and services

- **Pydantic — Validation and Configuration**

  - Create request and response schemas using Pydantic
  - Implement field validators and input validation
  - Represent application status using `Literal` or an `Enum` type
  - Use `pydantic-settings` for application configuration
  - Keep configuration and environment-specific settings separate from application logic

- **SQLAlchemy — Database Layer**

  - Create the following models:
    - `User`
    - `Company`
    - `Application`
    - `InterviewStage`
  - Define relationships between users, companies, applications, and interview stages
  - Use asynchronous SQLAlchemy sessions
  - Implement proper database session management
  - Handle database operations asynchronously
  - Maintain data integrity using appropriate constraints and relationships
  - Associate each application with its owner and the relevant company

- **Alembic — Database Migrations**

  - Configure Alembic for database schema management
  - Create at least **2 database migrations**
  - Implement a database seeder that populates companies and sample applications
  - Ensure migrations can be applied and rolled back appropriately

- **REST API — Application Management**

  - Implement CRUD operations for job applications
  - Support the following features:
    - Create job applications
    - Retrieve individual applications and application listings
    - Update application details and status
    - Delete applications
    - Associate applications with companies
    - Record interview stages and their details
    - Add and update notes for applications
  - Implement `skip` and `limit` pagination
  - Filter applications by:
    - Status
    - Company
  - Search applications by role
  - Validate inputs and return appropriate HTTP status codes
  - Track application creation and status-change timestamps where applicable

- **Authentication and Authorization**

  - Implement JWT-based user registration and login
  - Hash passwords securely before storing them
  - Protect private routes using FastAPI's `Depends()`
  - Ensure users can view, create, update, and delete only their own applications
  - Prevent unauthorized access to another user's applications, interview stages, and notes
  - Validate JWTs and handle expired or invalid tokens
  - Keep authentication and authorization logic separate from route handlers

- **Background Tasks — Application Reminders**

  - Implement a background task to identify applications that have remained in the `Applied` status for **7 or more days**
  - Generate a reminder log entry for each eligible application
  - Include relevant information such as application ID, company, role, current status, and reminder timestamp
  - Use the application's status-change timestamp to determine how long it has remained in the `Applied` status
  - Avoid generating duplicate reminders for the same application and reminder period
  - Ensure reminder processing does not unintentionally block API responses
  - Keep reminder detection and logging logic separate from route handlers

- **Observability — Structured Request Logging**

  - Implement request-logging middleware
  - Generate a unique trace ID for every request
  - Include the trace ID in structured JSON logs
  - Log relevant request information, including HTTP method, path, status code, and request duration
  - Log important application events, including status changes and reminder generation
  - Ensure trace IDs can be used to correlate logs across a request lifecycle

- **Health Checks**

  - Implement the `/health` endpoint to verify application health
  - Implement the `/readiness` endpoint to verify that the application is ready to serve requests
  - Check database connectivity as part of readiness verification
  - Return appropriate HTTP status codes and response payloads

- **Database Diagram**

  - Create a database schema diagram representing the application models
  - Include tables, columns, primary keys, foreign keys, and relationships
  - Export the diagram and include it in the project repository
  - Ensure the diagram reflects the current database schema

- **Integration Tests**

  - Use FastAPI's `TestClient` to test the API
  - Implement a minimum of **80% route coverage**
  - Tests must cover:
    - User registration and login
    - JWT authentication and ownership restrictions
    - Application CRUD operations
    - Company associations
    - Interview stage management
    - Application notes
    - Status validation and status transitions
    - Pagination, filtering, and role search
    - Background reminder task triggering for applications in `Applied` status for 7 or more days
    - Prevention of duplicate reminder entries
    - Structured request logging and trace IDs
    - Unauthorized access and invalid tokens
    - Health and readiness endpoints
  - Test successful responses and expected failure scenarios
  - Isolate test data and database state to ensure repeatable test runs

- **Makefile**

  - Include the following targets:
    - `install` — Install project dependencies
    - `lint` — Run code quality checks
    - `test` — Run the test suite and report coverage
    - `migrate` — Apply database migrations
    - `seed` — Populate the database with sample companies and applications
    - `run` — Start the FastAPI application