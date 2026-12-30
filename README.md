I'll give you a full-stack technical interview challenge designed to evaluate how well you work with Django, HTMX, and Alpine.js together.

The challenge is intentionally similar to something you might receive in a real-world technical interview. It evaluates architecture, backend development, frontend interactions, and code quality—not just whether you can make something work.

Technical Challenge: Build a Mini Project Management System

Difficulty: Intermediate → Advanced
Suggested time: 4–6 hours
Stack:

- Backend: Django
- Frontend interactions: HTMX
- Frontend state management: Alpine.js
- Database: PostgreSQL or SQLite
- Styling: Your choice (Tailwind CSS, Bootstrap, or plain CSS)

1. The Problem

Build a lightweight project management application where users can manage projects and their associated tasks.

The application should feel interactive and responsive without relying on a JavaScript framework like React or Vue.

Your goal is to demonstrate that you understand how Django, HTMX, and Alpine.js complement each other.

2. Functional Requirements

Feature 1: Project Management

Users should be able to:

- Create projects.
- View a list of projects.
- Edit project details.
- Delete projects.
- See the number of tasks associated with each project.

A project should contain:

Field | Type
id | Integer
name | String
description | Text
created_at | DateTime

HTMX requirements:

- Creating a project should update the project list without reloading the page.
- Editing a project should happen inside a modal.
- Deleting a project should remove its card dynamically.

Alpine.js requirements:

- Control modal visibility.
- Handle modal interactions.
- Close the modal when clicking outside it or pressing Escape.

Feature 2: Task Management

Each project can have multiple tasks.

A task should contain:

Field | Type
id | Integer
project | ForeignKey
title | String
description | Text
status | Choice
priority | Choice
due_date | Date
created_at | DateTime

Task statuses:

- TODO
- IN_PROGRESS
- DONE

Task priorities:

- LOW
- MEDIUM
- HIGH

Users should be able to:

- Create tasks.
- Edit tasks.
- Delete tasks.
- Change task status.
- Filter tasks by status.
- Filter tasks by priority.

HTMX requirements:

- Creating a task updates the task list dynamically.
- Changing task status updates only the affected task.
- Filtering tasks should happen without a full-page reload.
- Deleting a task removes it from the interface.

Alpine.js requirements:

- Implement dropdown interactions.
- Handle client-side UI state.
- Display confirmation dialogs before destructive actions.

Feature 3: Search and Filtering

Implement a search bar that allows users to search tasks by title.

Requirements:

- Search as the user types.
- Debounce requests by approximately 300–500 milliseconds.
- Combine search with status filtering.
- Display a loading indicator while waiting for results.
- Display an appropriate empty state when no tasks match.

Hint: HTMX has built-in support for request triggering, delays, indicators, and swapping HTML fragments.

For example:

HTMLWrap linesCopy code

<input
    type="search"
    name="q"
    hx-get="/tasks/search/"
    hx-trigger="keyup changed delay:400ms"
    hx-target="#task-list"
    hx-indicator="#loading"
/>


3. Technical Requirements

These requirements are particularly important during the evaluation.

Django

Your implementation should demonstrate:

- Proper Django models and relationships.
- Class-based or function-based views (your choice).
- Form validation.
- Proper HTTP methods.
- Django messages where appropriate.
- CSRF protection.
- Pagination.
- Query optimization (select_related, prefetch_related).
- Separation of business logic from presentation logic.

HTMX

I expect you to demonstrate:

- hx-get
- hx-post
- hx-delete
- hx-patch or hx-put
- hx-target
- hx-swap
- hx-trigger
- hx-indicator
- hx-confirm

You don't need to use every attribute, but you should demonstrate a solid understanding of how HTMX works.

Alpine.js

I expect you to demonstrate:

- x-data
- x-show
- x-model
- x-on
- x-bind
- x-transition
- Alpine.store() (optional)

Important: Don't use Alpine.js to implement functionality that HTMX should handle.

I want to see that you understand the distinction:

- Django: Business logic, persistence, validation, and server-side rendering.
- HTMX: Server communication and dynamic HTML updates.
- Alpine.js: Local UI state and client-side interactions.

4. Bonus Challenges

These are optional but will help distinguish an intermediate developer from a senior developer.

Bonus A: Optimistic UI

When changing a task's status, update the interface immediately and handle potential server errors gracefully.

Bonus B: Drag and Drop

Allow users to drag tasks between TODO, IN_PROGRESS, and DONE columns.

You can use a lightweight drag-and-drop library, but HTMX should handle persistence.

Bonus C: Activity Log

Track important events:

- Project created.
- Task created.
- Task status changed.
- Task deleted.

Display an activity timeline on the project detail page.

Bonus D: Permissions

Implement user authentication and ensure users can only access their own projects and tasks.

Bonus E: Testing

Write tests covering:

- Model relationships.
- Form validation.
- View permissions.
- HTMX responses.
- Task filtering.
- Task status changes.

5. Evaluation Criteria

I'll evaluate your implementation using the following scorecard.

Category | Points
Django architecture and models | 15
Django views and business logic | 15
HTMX implementation | 20
Alpine.js implementation | 15
Frontend UX and responsiveness | 10
Code quality and maintainability | 10
Validation and error handling | 5
Testing | 10
Total | 100

How I'll interpret your score

Score | Assessment
0–49 | Junior
50–69 | Junior+/Mid-level
70–84 | Mid-level
85–94 | Strong Mid-level / Senior
95–100 | Senior-level

These are approximate interview benchmarks, not universal industry standards.

6. Interview Rules

I'd like to make this a realistic technical interview.

1. You can use Django documentation.
2. You can use HTMX and Alpine.js documentation.
3. You can use Google or Stack Overflow.
4. You can use AI tools, but you should understand every line of code.
5. Don't sacrifice architecture for speed.
6. Don't use React, Vue, or another frontend framework.

Most importantly: I won't evaluate you based only on whether the application works. I'll evaluate the decisions you make along the way.

7. How We'll Conduct the Interview

Here's how I suggest we work:

Phase 1 — Architecture

Before writing code, send me:

- Your proposed Django models.
- Your application structure.
- Your URL structure.
- How you'll divide responsibilities between Django, HTMX, and Alpine.js.

I'll review your architecture as a technical interviewer.

Phase 2 — Implementation

Build the application and share your code with me.

I'll review:

- Django implementation.
- HTMX interactions.
- Alpine.js usage.
- Potential bugs.
- Architectural decisions.

Phase 3 — Technical Interview

I'll ask you questions based on your implementation, including scenarios such as:

- Why did you use HTMX instead of Fetch API?
- When would you use Alpine.js instead of HTMX?
- How would you prevent race conditions during simultaneous requests?
- How would you handle validation errors in an HTMX form?
- How would you avoid N+1 database queries?
- How would you scale this application?

Phase 4 — Final Assessment

You'll receive:

- A score out of 100.
- Your technical strengths.
- Your weaknesses.
- Code improvement recommendations.
- Your estimated engineering level.
- What you should study to reach the next level.

🚀 Let's start the interview.

Your first task: Design the architecture.

Don't write any code yet.

Explain how you would structure this application, including the Django models, views, URLs, templates, and the responsibilities of HTMX and Alpine.js.

I'll act as your interviewer, challenge your decisions, and give you feedback.

One rule: I'll be rigorous. I won't automatically agree with your architectural decisions. I'll ask you to justify them just as a real senior engineer would.
