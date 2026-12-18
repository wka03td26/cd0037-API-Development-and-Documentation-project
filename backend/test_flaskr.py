import os
import unittest
from unittest.mock import patch

from flask import Flask, abort
from flaskr import create_app
from models import db, Question, Category, setup_db


class TriviaTestCase(unittest.TestCase):
    """This class represents the trivia test case"""

    def setUp(self):
        """Define test variables and initialize app."""
        self.database_path = os.environ.get("TEST_DATABASE_URL")
        if not self.database_path:
            self.fail("TEST_DATABASE_URL must point to a dedicated test database")

        # Create app with the test configuration
        self.app = create_app({
            "SQLALCHEMY_DATABASE_URI": self.database_path,
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
            "TESTING": True
        })
        self.client = self.app.test_client()

        # Bind the app to the current context and create all tables
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        """Executed after each test"""
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_setup_db_uses_database_url_environment_variable(self):
        database_url = "sqlite:///:memory:"
        app = Flask(__name__)

        with patch.dict(os.environ, {"DATABASE_URL": database_url}):
            setup_db(app)

        self.assertEqual(app.config["SQLALCHEMY_DATABASE_URI"], database_url)

    def test_setup_db_requires_database_url(self):
        app = Flask(__name__)

        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "DATABASE_URL"):
                setup_db(app)

    def test_cors_preflight_allows_cross_origin_json_without_credentials(self):
        origin = "https://frontend.example"

        response = self.client.options(
            "/questions",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.headers.get("Access-Control-Allow-Origin"),
            origin,
        )
        self.assertIn(
            "POST",
            response.headers.get("Access-Control-Allow-Methods", ""),
        )
        self.assertNotIn("Access-Control-Allow-Credentials", response.headers)

    """
    TODO
    Write at least one test for each test for successful operation and for expected errors.
    """

    def test_get_categories(self):
        with self.app.app_context():
            category = Category(type="Test category")
            db.session.add(category)
            db.session.commit()
            category_id = str(category.id)

        response = self.client.get("/categories")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["categories"][category_id],
            "Test category",
        )

    def test_get_categories_returns_500_when_query_fails(self):
        self.app.config["PROPAGATE_EXCEPTIONS"] = False

        with self.app.app_context():
            with self.assertLogs(self.app.logger, level="ERROR"):
                with patch.object(Category, "query") as categories_query:
                    categories_query.order_by.side_effect = RuntimeError(
                        "database unavailable"
                    )
                    response = self.client.get("/categories")

        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.get_json(),
            {"success": False, "error": "Internal server error"},
        )

    def test_get_questions_paginates_ten_per_page(self):
        with self.app.app_context():
            db.session.query(Question).delete()
            db.session.query(Category).delete()

            category = Category(type="Science")
            db.session.add(category)
            db.session.flush()
            category_id = category.id

            db.session.add_all([
                Question(
                    question=f"Question {number}",
                    answer=f"Answer {number}",
                    category=category_id,
                    difficulty=1,
                )
                for number in range(11)
            ])
            db.session.commit()

        first_page = self.client.get("/questions").get_json()
        second_page = self.client.get("/questions?page=2").get_json()

        self.assertEqual(len(first_page["questions"]), 10)
        self.assertEqual(first_page["total_questions"], 11)
        self.assertEqual(first_page["categories"], {str(category_id): "Science"})
        self.assertIsNone(first_page["current_category"])
        self.assertEqual(len(second_page["questions"]), 1)
        self.assertEqual(second_page["questions"][0]["question"], "Question 10")
        self.assertEqual(second_page["total_questions"], 11)

    def test_get_questions_rejects_non_positive_page(self):
        response = self.client.get("/questions?page=0")

        self.assertEqual(response.status_code, 400)

    def test_create_question(self):
        with self.app.app_context():
            category = Category(type="Science")
            db.session.add(category)
            db.session.commit()
            category_id = category.id

        response = self.client.post(
            "/questions",
            json={
                "question": "What is Python?",
                "answer": "A programming language",
                "difficulty": 2,
                "category": category_id,
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json(), {"success": True})
        with self.app.app_context():
            question = Question.query.one()
            self.assertEqual(question.question, "What is Python?")
            self.assertEqual(question.answer, "A programming language")
            self.assertEqual(question.category, category_id)
            self.assertEqual(question.difficulty, 2)

    def test_create_question_rejects_missing_answer(self):
        with self.app.app_context():
            category = Category(type="Science")
            db.session.add(category)
            db.session.commit()
            category_id = category.id

        response = self.client.post(
            "/questions",
            json={
                "question": "What is Python?",
                "difficulty": 2,
                "category": category_id,
            },
        )

        self.assertEqual(response.status_code, 422)
        self.assertFalse(response.get_json()["success"])

    def test_delete_question(self):
        with self.app.app_context():
            category = Category(type="Science")
            db.session.add(category)
            db.session.flush()
            question = Question(
                question="What is Python?",
                answer="A programming language",
                category=category.id,
                difficulty=2,
            )
            db.session.add(question)
            db.session.commit()
            question_id = question.id

        response = self.client.delete(f"/questions/{question_id}")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(),
            {"success": True, "deleted": question_id},
        )
        with self.app.app_context():
            self.assertIsNone(db.session.get(Question, question_id))

    def test_delete_unknown_question_returns_404(self):
        response = self.client.delete("/questions/999999")

        self.assertEqual(response.status_code, 404)

    def test_search_questions_by_substring(self):
        with self.app.app_context():
            category = Category(type="Science")
            db.session.add(category)
            db.session.flush()
            db.session.add_all([
                Question("The title of the book", "Answer one", category.id, 1),
                Question("TITLE of the song", "Answer two", category.id, 2),
                Question("A different question", "Answer three", category.id, 3),
            ])
            db.session.commit()

        response = self.client.post(
            "/questions",
            json={"searchTerm": "title"},
        )
        result = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(result["total_questions"], 2)
        self.assertEqual(
            [question["question"] for question in result["questions"]],
            ["The title of the book", "TITLE of the song"],
        )
        self.assertIsNone(result["current_category"])

    def test_search_rejects_empty_term(self):
        response = self.client.post("/questions", json={"searchTerm": "  "})

        self.assertEqual(response.status_code, 422)
        self.assertFalse(response.get_json()["success"])

    def test_get_questions_by_category(self):
        with self.app.app_context():
            science = Category(type="Science")
            art = Category(type="Art")
            db.session.add_all([science, art])
            db.session.flush()
            science_id = science.id
            db.session.add_all([
                Question("Science question", "Answer", science_id, 1),
                Question("Art question", "Answer", art.id, 1),
            ])
            db.session.commit()

        response = self.client.get(f"/categories/{science_id}/questions")
        result = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(result["total_questions"], 1)
        self.assertEqual(result["current_category"], "Science")
        self.assertEqual(result["questions"][0]["question"], "Science question")

    def test_get_questions_by_unknown_category_returns_404_json(self):
        response = self.client.get("/categories/999999/questions")

        self.assertEqual(response.status_code, 404)
        self.assertFalse(response.get_json()["success"])

    def test_quiz_excludes_previous_questions_and_uses_category(self):
        with self.app.app_context():
            science = Category(type="Science")
            art = Category(type="Art")
            db.session.add_all([science, art])
            db.session.flush()
            first_question = Question(
                "First science question", "Answer", science.id, 1
            )
            next_question = Question(
                "Next science question", "Answer", science.id, 1
            )
            db.session.add_all([
                first_question,
                next_question,
                Question("Art question", "Answer", art.id, 1),
                Question("Art question", "Answer", art.id, 1),
            ])
            db.session.commit()
            previous_id = first_question.id
            next_id = next_question.id
            science_id = science.id

        response = self.client.post(
            "/quizzes",
            json={
                "previous_questions": [previous_id],
                "quiz_category": {"id": science_id, "type": "Science"},
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["question"]["id"], next_id)

    def test_quiz_returns_null_when_all_questions_were_seen(self):
        with self.app.app_context():
            category = Category(type="Science")
            db.session.add(category)
            db.session.flush()
            question = Question("Only question", "Answer", category.id, 1)
            db.session.add(question)
            db.session.commit()
            question_id = question.id

        response = self.client.post(
            "/quizzes",
            json={
                "previous_questions": [question_id],
                "quiz_category": {"id": 0},
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.get_json()["question"])

    def test_bad_request_error_is_json(self):
        response = self.client.post(
            "/quizzes",
            data="{",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["success"])

    def test_internal_server_error_is_json(self):
        self.app.add_url_rule(
            "/test-error",
            "test_error",
            lambda: abort(500),
        )

        response = self.client.get("/test-error")

        self.assertEqual(response.status_code, 500)
        self.assertFalse(response.get_json()["success"])


# Make the tests conveniently executable
if __name__ == "__main__":
    unittest.main()
