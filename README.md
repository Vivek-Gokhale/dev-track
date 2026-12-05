# DevTrack

DevTrack is a small Django API for reporters and engineering issues. Data is
stored in MySQL tables. `ReporterRecord` and `IssueRecord` provide persistence;
the plain Python entities and priority subclasses keep the requested OOP design.

## Run

The default database is MySQL at `127.0.0.1:3307`, using the `devtrack` database
and the `root` user. Set `DB_PASSWORD` to your MySQL password. MySQL 8.0.11 or
newer is required by the configured Django version.

From this directory, create and activate the virtual environment, install the
dependencies, configure the database, and apply the schema:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:DB_NAME = "devtrack"
$env:DB_USER = "root"
$env:DB_PASSWORD = "your_mysql_password"
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3307"
python manage.py migrate
python manage.py runserver
```

For Git Bash, use Bash environment-variable syntax instead:

```bash
export DB_NAME=devtrack
export DB_USER=root
export DB_HOST=127.0.0.1
export DB_PORT=3307
read -s -p 'MySQL password: ' DB_PASSWORD
echo
export DB_PASSWORD
python manage.py migrate
python manage.py runserver
```

The API is available at `http://127.0.0.1:8000/api/`.

## Endpoints

All POST requests use a JSON object as the request body.

| Method | Path | Behavior |
| --- | --- | --- |
| POST | `/api/reporters/` | Create a reporter using `id`, `name`, `email`, and `team`. |
| GET | `/api/reporters/` | Return all reporters. |
| GET | `/api/reporters/?id=1` | Return one reporter, or a 404 error. |
| POST | `/api/issues/` | Create an issue using `id`, `title`, `description`, `status`, `priority`, and `reporter_id`. |
| GET | `/api/issues/` | Return all issues. |
| GET | `/api/issues/?id=1` | Return one issue, or a 404 error. |
| GET | `/api/issues/?status=open` | Return issues with the requested status. |

Issue statuses are `open`, `in_progress`, `resolved`, and `closed`. Priorities
are `low`, `medium`, `high`, and `critical`. A `reporter_id` must reference an
existing reporter. Invalid input returns a JSON `error` and an appropriate
4xx status.

## Design decision

`Reporter` and `Issue` remain plain Python entities in `issues/models.py`, with
`CriticalIssue` and `LowPriorityIssue` overriding `describe()`. Separate Django
ORM records persist them in MySQL, and `IssueRecord.reporter` is a foreign key
that stores `reporter_id` and enforces the one-to-many relationship.

## Postman evidence

Before submission, save one successful request and one validation-failure
response from Postman as `screenshots/postman-success.png` and
`screenshots/postman-validation-error.png`, then add them here:

```markdown
![Successful request](screenshots/postman-success.png)
![Validation error](screenshots/postman-validation-error.png)
```

## Tests

Run the API tests with SQLite as an isolated in-memory test database:

```powershell
$env:DB_ENGINE = "sqlite"
python manage.py test
Remove-Item Env:DB_ENGINE
```

<img width="846" height="215" alt="image" src="https://github.com/user-attachments/assets/63ac1c3e-332d-44a7-b52d-427878829612" />
