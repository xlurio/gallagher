# gallagher

**gallagher** is a lightweight project management app. You keep your work in
**projects**, and every project opens a **kanban board** where its **tasks** move from
*to do* to *in progress* to *done*.

Everything happens on the page you are on: creating, editing, deleting, filtering and
searching update the screen immediately, without reloading or losing your place.

*The project is named in tribute to Susan C. Gallagher.*

![A project's kanban board](docs/screenshots/kanban-board.png)

## Contents

- [Getting started](#getting-started)
- [Projects](#projects)
- [The kanban board](#the-kanban-board)
- [Working with tasks](#working-with-tasks)
- [Moving a task to another status](#moving-a-task-to-another-status)
- [Filtering the board](#filtering-the-board)
- [Searching your tasks](#searching-your-tasks)
- [Task fields at a glance](#task-fields-at-a-glance)
- [Good to know](#good-to-know)

## Getting started

### Create an account

Open the app and choose **Sign up** in the top-right corner.

![Sign up page](docs/screenshots/sign-up.png)

Pick a username and a password, then type the password again to confirm it. The password
rules are listed under the password field: at least 8 characters, not entirely numeric,
not too similar to your username and not one of the most common passwords.

After you sign up you are signed in automatically and taken to your (currently empty)
projects page.

### Sign in

If you already have an account, use **Sign in**.

![Sign in page](docs/screenshots/sign-in.png)

Enter your username and password and select **Sign in**. If you forgot your password,
**Forgot your password?** walks you through resetting it.

### Sign out

**Sign out** sits in the top-right corner of every page, next to your username.

## Projects

The **Projects** page is the starting point. It lists the projects that belong to you,
newest first.

![The projects page](docs/screenshots/projects-list.png)

Each card shows:

- the **project name** — select it to open the project's kanban board,
- the **description** you wrote for the project,
- a **task counter** — the little badge with the list icon shows how many tasks the
  project contains,
- the **date** the project was created,
- **Edit** and **Delete** actions.

### Creating a project

Select **Create project** in the top-right corner of the projects page. A form opens in a
dialog asking for a **Name** and a **Description**.

![Creating a project](docs/screenshots/project-form-modal.png)

Select **Create** and the new card appears at the top of your project list straight away.
If you change your mind, select **Close** (or the ✕ in the dialog's corner) and nothing is
saved.

### Editing a project

Select **Edit** on a project card. The same dialog opens, already filled in with the
project's current name and description.

![Editing a project](docs/screenshots/project-edit-modal.png)

Select **Update** and the card is refreshed in place — the rest of the page stays exactly
where it was.

### Deleting a project

Select **Delete** on a project card. A confirmation dialog appears:

> Delete this project and all of its tasks?

Confirm and the project disappears from the list. **Deleting a project also deletes every
task inside it**, so make sure you no longer need its tasks before confirming. Cancelling
the dialog leaves everything untouched.

### When you have no projects yet

A new account (or one whose projects have all been deleted) shows a friendly empty state
instead of an empty page:

![Empty project list](docs/screenshots/projects-empty-state.png)

Select **Create project** to add your first one.

### On a phone or a narrow window

Cards stack into a single column and **Create project** becomes a full-width button:

![Projects page on a phone](docs/screenshots/projects-list-mobile.png)

## The kanban board

Select a project name on the projects page to open its board.

The board always shows three columns, in this order:

| Column | Tasks it holds |
| --- | --- |
| **To do** | Work that has not started yet. New tasks land here by default. |
| **In progress** | Work you are actively doing. |
| **Done** | Finished work. |

Each column header shows its name and a badge with the number of tasks it contains. A
column with nothing in it shows a **Drop tasks here** placeholder, which is also where you
can drag a task if you want to empty a column.

The board's header carries the project name and description, plus two actions:

- **Filter** — open the filter panel (see [Filtering the board](#filtering-the-board)),
- **Create task** — add a new task to this project.

The **Projects** link in the top bar — and the breadcrumb at the top of a board — takes
you back to the project list.

## Working with tasks

### What a task card shows

Each card on the board displays:

- the **title**,
- a short preview of the **description** (if you wrote one),
- a colour-coded **priority** badge — grey for *Low*, amber for *Medium*, red for *High*,
- a **status** badge — *To do*, *In progress* or *Done*,
- the **due date**, if you set one,
- a **delete** button (the bin icon) in the top-right corner.

### Creating a task

Select **Create task** on the board. A dialog asks for the task details.

![Creating a task](docs/screenshots/task-form-modal.png)

1. **Title** — required.
2. **Description** — optional, a few sentences about what "done" looks like.
3. **Status** — *To do*, *In progress* or *Done*; defaults to *To do*.
4. **Priority** — required; pick *low*, *medium* or *high*.
5. **Due date** — optional; use the date picker or type it.
6. Select **Create**.

The task appears immediately in the column that matches the status you picked, and that
column's counter goes up by one. If a filter is active on the board, the board stays
filtered after the task is created.

### Editing a task

Select anywhere on a task card (but not its delete button). The card's details open in
the same dialog, already filled in.

![Editing a task](docs/screenshots/task-edit-modal.png)

Change anything you like and select **Update**:

- if the **status** is unchanged, the card is updated in place;
- if you changed the **status**, the card moves to the new column and both column counters
  are updated.

### Fixing a validation message

If a required field is empty when you submit, the dialog stays open and the problem is
shown next to the field:

![A required field left empty](docs/screenshots/task-form-validation.png)

Correct the field and submit again — nothing you already typed is lost.

### Deleting a task

Select the bin icon on a task card. You are asked to confirm:

> Delete this task?

Confirming removes the card and updates the column counter. Cancelling leaves the task
alone. Selecting the bin does not open the task's edit dialog.

## Moving a task to another status

Drag a card by its body and drop it into another column. The card moves with the pointer,
and when you drop it:

- the task's **status** is saved as the status of the column you dropped it in,
- the **counters** of both the old and the new column are updated,
- the change is permanent — reloading the page keeps the task where you put it.

You cannot start a drag from a card's delete button, so it is hard to move a card by
accident.

If the change cannot be saved (for example because you lost your connection), the board
refreshes itself and the card returns to the column it was really in, so what you see
always matches what is stored.

You can achieve the same thing without dragging: open the task and change its **Status**
field.

## Filtering the board

Long boards are easier to read when you narrow them down. Select **Filter** to open the
filter panel on the right-hand side of the screen.

![The filter panel](docs/screenshots/task-filter-offcanvas.png)

- **Status is in** — type one or more status values separated by commas:
  `TODO`, `IN_PROGRESS`, `DONE`. For example `TODO,DONE` shows only tasks that are to do
  or done. Leave it empty to include every status.
- **Priority** — select one or more of **low**, **medium**, **high** (hold Ctrl, or ⌘ on
  a Mac, to pick more than one). Leave them all unselected to include every priority.
- **Apply** — narrow the board to the matching tasks.
- **Clear** — empty the fields and show the whole board again.

After you apply a filter, the board is rebuilt from the matching tasks, so each column's
counter reflects only what is shown and columns with no matches show the **Drop tasks
here** placeholder:

![The board filtered to high priority tasks](docs/screenshots/kanban-filtered.png)

While a filter is active:

- creating, editing, moving or deleting a task keeps the same filter applied;
- the filter is part of the page address, so reloading the page — or bookmarking or
  sharing the address — brings the same filtered board back.

## Searching your tasks

The search box in the top bar finds tasks by their **title and description**.

![Search results](docs/screenshots/task-search.png)

- Start typing and results appear below the box — you don't need to press Enter.
- The list is a snapshot of all *your* tasks, from every project, not just the board you
  are looking at.
- Each result shows the task's title, its status and a preview of its description.
- Results are ordered by relevance, and the search is forgiving about small typos.
- A spinner appears in the results box while the search is running.
- Select a result and the app opens that task's project board **with the task's dialog
  already open**, ready to edit.
- Press **Esc** (or click elsewhere) to close the results.

If nothing matches, the list says **No tasks match your search.**

## Task fields at a glance

| Field | Required | Notes |
| --- | --- | --- |
| **Title** | Yes | Shown on the card and used by the search |
| **Description** | No | A short preview is shown on the card, up to about 90 characters |
| **Status** | Yes | *To do*, *In progress*, *Done* — this is the column the task sits in |
| **Priority** | Yes | *low* (grey), *medium* (amber), *high* (red); there is no default, so choose one |
| **Due date** | No | Shown on the card as a month and day, e.g. `Jan 7` |
| **Created** | Automatic | Recorded when the task is created |

## Good to know

- **Your work is private.** Projects and tasks are only visible to the account that
  created them; other people's projects and tasks are not reachable from your session.
- **Deleting a project deletes its tasks.** There is no undo — confirm the dialog only
  when you mean it.
- **Deleting a task only affects that task.** The project and its other tasks stay.
- **The status of a task and the column it is in are the same thing.** Moving a card,
  editing a task's status and dragging it to another column are three ways of doing the
  same change.
- **A filter can hide a task you just created or edited.** If it does not match the
  active filter, clear the filter to see it again.
- **If your session ends**, the app takes you to the sign-in page instead of failing
  silently; sign in and carry on.
- **The layout adapts to small screens.** On a phone the board columns stack vertically
  and the project cards become one column.
