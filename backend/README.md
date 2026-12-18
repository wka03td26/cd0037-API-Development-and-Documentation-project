# Backend - Trivia API

## Setting up the Backend

### Install Dependencies

1. **Python 3** - Install Python 3 for your platform from the [Python downloads page](https://www.python.org/downloads/).

2. **Virtual Environment** - We recommend working within a virtual environment whenever using Python for projects. This keeps your dependencies for each project separate and organized. Instructions for setting up a virual environment for your platform can be found in the [python docs](https://packaging.python.org/guides/installing-using-pip-and-virtual-environments/)

3. **PIP Dependencies** - From the repository root, create and activate a virtual environment, then install the required dependencies:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`.

#### Key Pip Dependencies

- [Flask](http://flask.pocoo.org/) is a lightweight backend microservices framework. Flask is required to handle requests and responses.

- [SQLAlchemy](https://www.sqlalchemy.org/) is the Python SQL toolkit and ORM used to work with the database. The application is defined in `flaskr/__init__.py` and its models are in `models.py`.

- [Flask-CORS](https://flask-cors.readthedocs.io/en/latest/#) is the extension we'll use to handle cross-origin requests from our frontend server.

### Set up the Database

With Postgres running, create a `trivia` database:

```bash
createdb trivia
```

Populate the database using the `trivia.psql` file provided. From the `backend` folder in terminal run:

```bash
psql trivia < trivia.psql
```

### Run the Server

From the `backend` directory, activate the virtual environment and set the database connection strings. Replace `<password>` with the local PostgreSQL password; do not commit real credentials:

```bash
export DATABASE_URL='postgresql://postgres:<password>@localhost:5432/trivia'
export TEST_DATABASE_URL='postgresql://postgres:<password>@localhost:5432/trivia_test'
```

In Windows PowerShell, use `$env:DATABASE_URL = "..."` and `$env:TEST_DATABASE_URL = "..."`.

Then set Flask to load the `flaskr` application package and start the server:

```bash
export FLASK_APP=flaskr
flask run --reload
```

In Windows PowerShell, set the application with `$env:FLASK_APP = "flaskr"` before running `flask run --reload`.

The `--reload` flag will detect file changes and restart the server automatically.

## To Do Tasks

These are the files you'd want to edit in the backend:

1. `backend/flaskr/__init__.py`
2. `backend/test_flaskr.py`

One note before you delve into your tasks: for each endpoint, you are expected to define the endpoint and response data. The frontend will be a plentiful resource because it is set up to expect certain endpoints and response data formats already. You should feel free to specify endpoints in your own way; if you do so, make sure to update the frontend or you will get some unexpected behavior.

1. Use Flask-CORS to enable cross-domain requests and set response headers.
2. Create an endpoint to handle `GET` requests for questions, including pagination (every 10 questions). This endpoint should return a list of questions, number of total questions, current category, categories.
3. Create an endpoint to handle `GET` requests for all available categories.
4. Create an endpoint to `DELETE` a question using a question `ID`.
5. Create an endpoint to `POST` a new question, which will require the question and answer text, category, and difficulty score.
6. Create a `GET` endpoint to get questions based on category, matching the supplied frontend.
7. Create a `POST` endpoint to get questions based on a search term. It should return any questions for whom the search term is a substring of the question.
8. Create a `POST` endpoint to get questions to play the quiz. This endpoint should take a category and previous question parameters and return a random questions within the given category, if provided, and that is not one of the previous questions.
9. Create error handlers for all expected errors including 400, 404, 422, and 500.

## Documenting your Endpoints

All endpoints are relative to the backend server URL. CORS permits requests from all origins; browser credentials such as cookies are not enabled because this API does not use them.

### `GET /categories`

Returns all categories as an object whose keys are category IDs and whose values are category names.

- Request parameters: None
- Success response (`200 OK`):

```json
{
  "categories": {
    "1": "Science",
    "2": "Art",
    "3": "Geography",
    "4": "History",
    "5": "Entertainment",
    "6": "Sports"
  }
}
```

### `GET /questions?page=<page>`

Returns a page of questions, with 10 questions per page. `page` is an optional positive integer and defaults to `1`.

- Request parameter: `page` (query string)
- Success response (`200 OK`):

```json
{
  "questions": [
    {
      "id": 13,
      "question": "What is the largest lake in Africa?",
      "answer": "Lake Victoria",
      "category": 3,
      "difficulty": 2
    }
  ],
  "total_questions": 19,
  "categories": {
    "1": "Science",
    "2": "Art",
    "3": "Geography",
    "4": "History",
    "5": "Entertainment",
    "6": "Sports"
  },
  "current_category": null
}
```

The example shows one question for brevity; the `questions` array contains up to 10 entries, while `total_questions` counts all questions.

### `DELETE /questions/<question_id>`

Deletes the question with the given integer ID.

- Request parameter: `question_id` (path)
- Success response (`200 OK`):

```json
{
  "success": true,
  "deleted": 1
}
```

- If no question has that ID, the endpoint returns `404 Not Found`.

### `POST /questions`

This endpoint accepts one of two request bodies: one to add a question or one to search for questions.

#### Add a question

The `question` and `answer` must be non-empty strings. `category` must be an existing category ID, and `difficulty` must be an integer from 1 through 5.

- Request body:

```json
{
  "question": "What is a reusable Python code package called?",
  "answer": "A module",
  "difficulty": 2,
  "category": 1
}
```

- Success response (`201 Created`):

```json
{
  "success": true
}
```

#### Search questions

`searchTerm` must be a non-empty string. The search matches substrings without regard to letter case.

- Request body:

```json
{
  "searchTerm": "title"
}
```

- Success response (`200 OK`):

```json
{
  "questions": [
    {
      "id": 6,
      "question": "What was the title of the 1990 fantasy directed by Tim Burton about a young man with multi-bladed appendages?",
      "answer": "Edward Scissorhands",
      "category": 5,
      "difficulty": 3
    }
  ],
  "total_questions": 1,
  "current_category": null
}
```

### `GET /categories/<category_id>/questions`

Returns all questions in the category with the given integer ID.

- Request parameter: `category_id` (path)
- Success response (`200 OK`):

```json
{
  "questions": [
    {
      "id": 1,
      "question": "What is the largest lake in Africa?",
      "answer": "Lake Victoria",
      "category": 3,
      "difficulty": 2
    }
  ],
  "total_questions": 1,
  "current_category": "Geography"
}
```

- If the category ID does not exist, the endpoint returns `404 Not Found`.

### `POST /quizzes`

Returns a random question that has not already been asked. Omit `quiz_category` or set its `id` to `0` to draw from all categories; use an existing category ID to limit the quiz to that category. `previous_questions` may be an empty array. The frontend also sends `quiz_category.type`, but the API uses only its `id`.

- Request body:

```json
{
  "previous_questions": [1, 4],
  "quiz_category": {
    "id": 3,
    "type": "Geography"
  }
}
```

- Success response (`200 OK`):

```json
{
  "question": {
    "id": 15,
    "question": "The Taj Mahal is located in which Indian city?",
    "answer": "Agra",
    "category": 3,
    "difficulty": 2
  }
}
```

If there are no eligible questions left, `question` is `null`.

### Error responses

Client errors use this JSON shape:

```json
{
  "success": false,
  "error": "A description of the error"
}
```

- `400 Bad Request`: invalid JSON body or invalid page number.
- `404 Not Found`: requested question or category does not exist.
- `422 Unprocessable Entity`: request fields are missing or invalid.
- `500 Internal Server Error`: unexpected server-side failure.

## Testing

Write at least one test for the success and at least one error behavior of each endpoint using the unittest library.

To deploy the tests, run

```bash
export TEST_DATABASE_URL='postgresql://postgres:<password>@localhost:5432/trivia_test'
dropdb trivia_test
createdb trivia_test
psql trivia_test < trivia.psql
python test_flaskr.py
```

`TEST_DATABASE_URL` must point to a separate test database. The test teardown drops its tables.
