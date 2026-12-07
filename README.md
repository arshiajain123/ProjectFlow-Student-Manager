# ProjectFlow - Student Task Management System

ProjectFlow is a small Flask web app where students keep a list of their tasks. Each student registers an account, logs in, and adds tasks with a priority and an optional due date. The data is stored in a SQLite database.

## Features

- Register and log in with a username and password. Passwords are hashed with Werkzeug before they are saved, and login sessions are handled by Flask-Login.
- Add a task with a title, an optional description, a priority (Low, Medium or High, Medium by default) and an optional due date.
- Dashboard counts: total tasks, pending tasks and completed tasks for the logged-in user.
- Task list ("My Backlog") where each task shows its priority as a colored label and a colored bar on the left (red for High, yellow for Medium, gray for Low), its due date, and its status.
- Mark a task as done. Done tasks are struck through, and the Mark Done button is hidden for them.
- Delete a task.
- Mark Done and Delete only work on the logged-in user's own tasks, and both use POST requests.
- Logout.

## Tech stack

| Piece | Role |
| --- | --- |
| Python | Runtime |
| Flask | Web server and routing |
| Flask-SQLAlchemy | Database models and queries |
| SQLite | Database file (`instance/project_manager.db`, created on first run) |
| Flask-Login | Login sessions and protecting the dashboard |
| Werkzeug | Password hashing (`generate_password_hash`, `check_password_hash`) |
| Tailwind CSS (CDN) | Page styling, dark theme |
| Font Awesome (CDN) | Icons on the dashboard |

`requirements.txt` lists Flask, Flask-SQLAlchemy and Flask-Login without pinned versions.

## How it works

All of the code is in `app.py`. The two HTML pages are stored as strings inside `app.py` and rendered with `render_template_string`, so there is no `templates` folder.

**Database models**

| Model | Fields |
| --- | --- |
| `User` | `id`, `username` (unique), `password` (a hash), `tasks` |
| `Task` | `id`, `title`, `description`, `priority` (default `Medium`), `deadline` (a date), `status` (default `Pending`), `user_id` |

The tables are created automatically when the app starts (`db.create_all()`).

**Routes**

| Route | Method | What it does |
| --- | --- | --- |
| `/` | GET | Sends logged-in users to the dashboard and everyone else to the login page |
| `/login` | GET, POST | Checks the username and the password hash, then logs the user in |
| `/register` | GET, POST | Creates a new account if the username is not taken |
| `/dashboard` | GET | Shows the logged-in user's tasks and counts (login required) |
| `/add_task` | POST | Adds a task for the logged-in user |
| `/complete/<id>` | POST | Sets one of the user's tasks to `Done` |
| `/delete/<id>` | POST | Deletes one of the user's tasks |
| `/logout` | GET | Logs the user out |

The secret key used for login sessions comes from the `SECRET_KEY` environment variable. If that is not set, the app generates a random key each time it starts.

## Setup

```bash
git clone https://github.com/arshiajain123/ProjectFlow-Student-Manager.git
cd ProjectFlow-Student-Manager
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5001` in your browser. Register an account first, then log in.

The pages load Tailwind CSS and Font Awesome from a CDN, so you need an internet connection for the styling to show.

## Screenshots

<img width="959" height="473" alt="Login_page" src="https://github.com/user-attachments/assets/d5e92eb2-8d23-4e76-ae71-e4ee82edf2e0" />
<img width="959" height="475" alt="Home_page" src="https://github.com/user-attachments/assets/abeb2222-4c0f-44af-9903-568ca84f0896" />
<img width="237" height="273" alt="Creating_a_task" src="https://github.com/user-attachments/assets/8d13b66b-badc-4652-828e-f302c994dbe1" />
<img width="263" height="348" alt="Choosing_date" src="https://github.com/user-attachments/assets/6462130d-8f88-4245-b55a-2ecfa1b123f5" />
<img width="958" height="472" alt="Task_created_and_completed" src="https://github.com/user-attachments/assets/4294aa77-5fa8-4817-8183-61adf555681b" />

## Known limitations

- There is no way to edit a task after it is added, and no way to move a done task back to pending. To change a task, delete it and add it again.
- Tasks are sorted by the priority text in alphabetical order, so they appear as High, Low, Medium, not High, Medium, Low.
- The date is stored only when a task is added. The app does not flag tasks that are overdue.
- The server does not check the form data. A task sent without a title, or with a due date that is not in `YYYY-MM-DD` form, causes a server error. The browser normally stops an empty title because the title field is marked as required.
- If `SECRET_KEY` is not set, a new random key is used on every restart, so users have to log in again after a restart.
- The app runs with Flask's debug mode on (`debug=True`), which is meant for local development only.
