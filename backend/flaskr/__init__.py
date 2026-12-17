from flask import Flask, request, abort, jsonify
from flask_cors import CORS
import random

from models import setup_db, Question, Category, db

QUESTIONS_PER_PAGE = 10

def create_app(test_config=None):
    # create and configure the app
    app = Flask(__name__)

    if test_config is None:
        setup_db(app)
    else:
        database_path = test_config.get('SQLALCHEMY_DATABASE_URI')
        setup_db(app, database_path=database_path)

    CORS(app, origins="*")

    with app.app_context(): # Create all database tables within the app context. war vorher in models.py
        db.create_all() # Create all tables defined in the models


    def get_categories_data():
        return {
            str(category.id): category.type
            for category in Category.query.order_by(Category.id).all()
        }


    """
    @TODO:
    Create an endpoint to handle GET requests
    for all available categories.
    """
    @app.route('/categories', methods=['GET'])
    def get_categories():
        return jsonify({'categories': get_categories_data()})


    """
    @TODO:
    Create an endpoint to handle GET requests for questions,
    including pagination (every 10 questions).
    This endpoint should return a list of questions,
    number of total questions, current category, categories.

    TEST: At this point, when you start the application
    you should see questions and categories generated,
    ten questions per page and pagination at the bottom of the screen for three pages.
    Clicking on the page numbers should update the questions.
    """
    @app.route('/questions', methods=['GET'])
    def get_questions():
        page_value = request.args.get('page', '1')
        try:
            page = int(page_value)
        except ValueError:
            abort(400, description='page must be a positive integer')

        if page < 1:
            abort(400, description='page must be a positive integer')

        total_questions = Question.query.count()
        questions = (
            Question.query
            .order_by(Question.id)
            .offset((page - 1) * QUESTIONS_PER_PAGE)
            .limit(QUESTIONS_PER_PAGE)
            .all()
        )

        return jsonify({
            'questions': [question.format() for question in questions],
            'total_questions': total_questions,
            'categories': get_categories_data(),
            'current_category': None,
        })

    """
    @TODO:
    Create an endpoint to DELETE question using a question ID.

    TEST: When you click the trash icon next to a question, the question will be removed.
    This removal will persist in the database and when you refresh the page.
    """
    @app.route('/questions/<int:question_id>', methods=['DELETE'])
    def delete_question(question_id):
        question = db.session.get(Question, question_id)
        if question is None:
            abort(404, description='Question not found')

        db.session.delete(question)
        db.session.commit()

        return jsonify({'success': True, 'deleted': question_id})

    """
    @TODO:
    Create an endpoint to POST a new question,
    which will require the question and answer text,
    category, and difficulty score.

    TEST: When you submit a question on the "Add" tab,
    the form will clear and the question will appear at the end of the last page
    of the questions list in the "List" tab.
    """
    @app.route('/questions', methods=['POST'])
    def create_question():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            abort(400, description='Request body must be a JSON object')

        if 'searchTerm' in payload:
            search_term = payload['searchTerm']
            if not isinstance(search_term, str) or not search_term.strip():
                abort(422, description='searchTerm must be a non-empty string')

            matching_questions = (
                Question.query
                .filter(Question.question.ilike(f'%{search_term.strip()}%'))
                .order_by(Question.id)
                .all()
            )
            return jsonify({
                'questions': [
                    question.format() for question in matching_questions
                ],
                'total_questions': len(matching_questions),
                'current_category': None,
            })

        question_text = payload.get('question')
        answer_text = payload.get('answer')
        if not isinstance(question_text, str) or not question_text.strip():
            abort(422, description='question must be a non-empty string')
        if not isinstance(answer_text, str) or not answer_text.strip():
            abort(422, description='answer must be a non-empty string')

        category_value = payload.get('category')
        difficulty_value = payload.get('difficulty')
        if (
            isinstance(category_value, bool)
            or isinstance(difficulty_value, bool)
            or not isinstance(category_value, (int, str))
            or not isinstance(difficulty_value, (int, str))
        ):
            abort(422, description='category and difficulty must be integers')

        try:
            category_id = int(category_value)
            difficulty = int(difficulty_value)
        except ValueError:
            abort(422, description='category and difficulty must be integers')

        category = db.session.get(Category, category_id)
        if category is None:
            abort(422, description='category does not exist')
        if difficulty not in range(1, 6):
            abort(422, description='difficulty must be between 1 and 5')

        question = Question(
            question=question_text.strip(),
            answer=answer_text.strip(),
            category=category_id,
            difficulty=difficulty,
        )
        db.session.add(question)
        db.session.commit()

        return jsonify({'success': True}), 201

    """
    @TODO:
    Create a POST endpoint to get questions based on a search term.
    It should return any questions for whom the search term
    is a substring of the question.

    TEST: Search by any phrase. The questions list will update to include
    only question that include that string within their question.
    Try using the word "title" to start.
    """

    """
    @TODO:
    Create a GET endpoint to get questions based on category.

    TEST: In the "List" tab / main screen, clicking on one of the
    categories in the left column will cause only questions of that
    category to be shown.
    """
    @app.route('/categories/<int:category_id>/questions', methods=['GET'])
    def get_questions_by_category(category_id):
        category = db.session.get(Category, category_id)
        if category is None:
            abort(404, description='Category not found')

        questions = (
            Question.query
            .filter_by(category=category_id)
            .order_by(Question.id)
            .all()
        )
        return jsonify({
            'questions': [question.format() for question in questions],
            'total_questions': len(questions),
            'current_category': category.type,
        })

    """
    @TODO:
    Create a POST endpoint to get questions to play the quiz.
    This endpoint should take category and previous question parameters
    and return a random questions within the given category,
    if provided, and that is not one of the previous questions.

    TEST: In the "Play" tab, after a user selects "All" or a category,
    one question at a time is displayed, the user is allowed to answer
    and shown whether they were correct or not.
    """
    @app.route('/quizzes', methods=['POST'])
    def get_quiz_question():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            abort(400, description='Request body must be a JSON object')

        previous_questions = payload.get('previous_questions', [])
        if not isinstance(previous_questions, list) or any(
            isinstance(question_id, bool)
            or not isinstance(question_id, int)
            or question_id < 1
            for question_id in previous_questions
        ):
            abort(422, description='previous_questions must be a list of IDs')

        quiz_category = payload.get('quiz_category')
        category_id = 0
        if quiz_category is not None:
            if not isinstance(quiz_category, dict):
                abort(422, description='quiz_category must be an object')

            category_value = quiz_category.get('id', 0)
            if isinstance(category_value, bool) or not isinstance(
                category_value, (int, str)
            ):
                abort(422, description='quiz_category.id must be an integer')

            try:
                category_id = int(category_value)
            except ValueError:
                abort(422, description='quiz_category.id must be an integer')

            if category_id < 0:
                abort(422, description='quiz_category.id must not be negative')
            if category_id and db.session.get(Category, category_id) is None:
                abort(422, description='quiz category does not exist')

        questions_query = Question.query
        if category_id:
            questions_query = questions_query.filter_by(category=category_id)
        if previous_questions:
            questions_query = questions_query.filter(
                ~Question.id.in_(previous_questions)
            )

        available_questions = questions_query.all()
        question = (
            random.choice(available_questions).format()
            if available_questions
            else None
        )
        return jsonify({'question': question})

    """
    @TODO:
    Create error handlers for all expected errors
    including 404 and 422.
    """

    @app.errorhandler(400)
    @app.errorhandler(404)
    @app.errorhandler(422)
    def handle_client_error(error):
        return jsonify({
            'success': False,
            'error': error.description,
        }), error.code

    @app.errorhandler(500)
    def handle_server_error(error):
        return jsonify({
            'success': False,
            'error': 'Internal server error',
        }), 500

    return app

