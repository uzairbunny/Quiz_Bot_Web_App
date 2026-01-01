from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import and_
import random
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quizbot.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=True)
    score = db.Column(db.Integer, default=0)
    questions_answered = db.Column(db.Integer, default=0)
    
    def __repr__(self):
        return f'<User {self.user_id}: {self.score}>'

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(20), nullable=False)  # 'multiple_choice' or 'true_false'
    options = db.Column(db.Text, nullable=True)  # JSON string for multiple choice options
    correct_answer = db.Column(db.String(100), nullable=False)
    explanation = db.Column(db.Text, nullable=True)
    
    def __repr__(self):
        return f'<Question {self.category}: {self.question_text[:50]}>'

class UserProgress(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(50), db.ForeignKey('user.user_id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
    answered_correctly = db.Column(db.Boolean, nullable=False)
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    user = db.relationship('User', backref=db.backref('progress', lazy=True))
    question = db.relationship('Question', backref=db.backref('attempts', lazy=True))

class QuizSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(50), db.ForeignKey('user.user_id'), nullable=False)
    subject = db.Column(db.String(50), nullable=False)  # 'all' for any subject
    quiz_length = db.Column(db.Integer, nullable=False)
    questions_asked = db.Column(db.Integer, default=0)
    correct_answers = db.Column(db.Integer, default=0)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    user = db.relationship('User', backref=db.backref('quiz_sessions', lazy=True))

# Initialize database and sample data
def init_db():
    db.create_all()
    
    # Add sample questions if database is empty
    if Question.query.count() == 0:
        sample_questions = [
            # Math Questions
            Question(
                category="Math",
                question_text="What is 15 × 8?",
                question_type="multiple_choice",
                options=json.dumps(["120", "115", "125", "130"]),
                correct_answer="120",
                explanation="15 × 8 = 120"
            ),
            Question(
                category="Math",
                question_text="Is 17 a prime number?",
                question_type="true_false",
                correct_answer="True",
                explanation="17 is only divisible by 1 and itself"
            ),
            Question(
                category="Math",
                question_text="What is the square root of 144?",
                question_type="multiple_choice",
                options=json.dumps(["12", "14", "16", "18"]),
                correct_answer="12",
                explanation="12 × 12 = 144"
            ),
            
            # History Questions
            Question(
                category="History",
                question_text="In what year did World War II end?",
                question_type="multiple_choice",
                options=json.dumps(["1945", "1944", "1946", "1943"]),
                correct_answer="1945",
                explanation="World War II ended in 1945"
            ),
            Question(
                category="History",
                question_text="Was Julius Caesar assassinated on the Ides of March?",
                question_type="true_false",
                correct_answer="True",
                explanation="Julius Caesar was assassinated on March 15, 44 BC"
            ),
            
            # Science Questions
            Question(
                category="Science",
                question_text="What is the chemical symbol for gold?",
                question_type="multiple_choice",
                options=json.dumps(["Au", "Ag", "Fe", "Hg"]),
                correct_answer="Au",
                explanation="Au is the Latin symbol for gold (Aurum)"
            ),
            Question(
                category="Science",
                question_text="Water boils at 100 degrees Celsius at sea level.",
                question_type="true_false",
                correct_answer="True",
                explanation="Water's boiling point is 100°C at standard atmospheric pressure"
            ),
            
            # Geography Questions
            Question(
                category="Geography",
                question_text="What is the capital of Australia?",
                question_type="multiple_choice",
                options=json.dumps(["Sydney", "Melbourne", "Canberra", "Perth"]),
                correct_answer="Canberra",
                explanation="Canberra is the capital city of Australia"
            ),
            Question(
                category="Geography",
                question_text="The Nile is the longest river in the world.",
                question_type="true_false",
                correct_answer="True",
                explanation="The Nile River is approximately 6,650 km long"
            ),
        ]
        
        db.session.add_all(sample_questions)
        db.session.commit()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/start_quiz', methods=['POST'])
def start_quiz():
    data = request.json
    user_id = data.get('user_id', 'anonymous')
    subject = data.get('subject', 'all')  # 'all' means any subject
    quiz_length = data.get('quiz_length', 10)  # Default 10 questions
    
    # Get or create user
    user = User.query.filter_by(user_id=user_id).first()
    if not user:
        user = User(user_id=user_id, name=data.get('name', 'Anonymous'))
        db.session.add(user)
        db.session.commit()
    
    # Get quiz session
    quiz_session = QuizSession.query.filter_by(user_id=user_id, active=True).first()
    if not quiz_session:
        # Create new quiz session
        quiz_session = QuizSession(
            user_id=user_id,
            subject=subject,
            quiz_length=quiz_length,
            questions_asked=0,
            correct_answers=0
        )
        db.session.add(quiz_session)
        db.session.commit()
    
    # Check if quiz is already completed
    if quiz_session.questions_asked >= quiz_session.quiz_length:
        # Quiz completed
        quiz_session.active = False
        db.session.commit()
        
        return jsonify({
            'quiz_completed': True,
            'final_score': quiz_session.correct_answers,
            'total_questions': quiz_session.quiz_length,
            'accuracy': round((quiz_session.correct_answers / quiz_session.quiz_length) * 100, 1) if quiz_session.quiz_length > 0 else 0
        })
    
    # Get next question for this session
    question = get_next_question_for_session(quiz_session)
    
    if not question:
        # Quiz completed
        quiz_session.active = False
        db.session.commit()
        
        return jsonify({
            'quiz_completed': True,
            'final_score': quiz_session.correct_answers,
            'total_questions': quiz_session.quiz_length,
            'accuracy': round((quiz_session.correct_answers / quiz_session.quiz_length) * 100, 1) if quiz_session.quiz_length > 0 else 0
        })
    
    # Update session progress
    quiz_session.questions_asked += 1
    db.session.commit()
    
    return jsonify({
        'user_id': user.user_id,
        'question': {
            'id': question.id,
            'text': question.question_text,
            'type': question.question_type,
            'options': json.loads(question.options) if question.options else None,
            'category': question.category
        },
        'score': user.score,
        'questions_answered': user.questions_answered,
        'quiz_progress': {
            'current_question': quiz_session.questions_asked,
            'total_questions': quiz_session.quiz_length,
            'subject': quiz_session.subject
        }
    })

@app.route('/api/submit_answer', methods=['POST'])
def submit_answer():
    data = request.json
    user_id = data['user_id']
    question_id = data['question_id']
    user_answer = data['answer']
    
    user = User.query.filter_by(user_id=user_id).first()
    question = Question.query.get(question_id)
    quiz_session = QuizSession.query.filter_by(user_id=user_id, active=True).first()
    
    if not user or not question:
        return jsonify({'error': 'Invalid user or question'}), 400
    
    # Check if answer is correct
    is_correct = user_answer == question.correct_answer
    
    # Update user progress
    progress = UserProgress(
        user_id=user_id,
        question_id=question_id,
        answered_correctly=is_correct
    )
    db.session.add(progress)
    
    # Update user stats
    user.questions_answered += 1
    if is_correct:
        user.score += 10
    
    # Update quiz session stats
    if quiz_session:
        if is_correct:
            quiz_session.correct_answers += 1
    
    db.session.commit()
    
    return jsonify({
        'correct': is_correct,
        'correct_answer': question.correct_answer,
        'explanation': question.explanation,
        'score': user.score,
        'questions_answered': user.questions_answered,
        'streak': get_user_streak(user_id),
        'quiz_progress': quiz_session.quiz_length - quiz_session.questions_asked if quiz_session else None
    })

@app.route('/api/get_progress', methods=['GET'])
def get_progress():
    user_id = request.args.get('user_id', 'anonymous')
    user = User.query.filter_by(user_id=user_id).first()
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Get recent progress
    recent_progress = UserProgress.query.filter_by(user_id=user_id).order_by(UserProgress.timestamp.desc()).limit(10).all()
    
    return jsonify({
        'user_id': user.user_id,
        'name': user.name,
        'score': user.score,
        'questions_answered': user.questions_answered,
        'accuracy': round((user.score / max(user.questions_answered * 10, 1)) * 100, 1) if user.questions_answered > 0 else 0,
        'recent_progress': [
            {
                'question_id': p.question_id,
                'correct': p.answered_correctly,
                'timestamp': p.timestamp.isoformat()
            } for p in recent_progress
        ]
    })

def get_random_question():
    """Get a random question from the database"""
    count = Question.query.count()
    if count == 0:
        return None
    
    random_offset = random.randint(0, count - 1)
    return Question.query.offset(random_offset).first()

def get_next_question_for_session(quiz_session):
    """Get the next question for a quiz session, respecting subject filter"""
    # Get questions already asked in this specific session
    # We need to find questions that were answered during this session's timeframe
    asked_questions = []
    
    # Get the session start time to filter progress records
    asked_questions_query = db.session.query(UserProgress.question_id).filter(
        and_(
            UserProgress.user_id == quiz_session.user_id,
            UserProgress.timestamp >= quiz_session.created_at
        )
    ).all()
    
    asked_questions = [q[0] for q in asked_questions_query]
    
    # Build query based on subject
    query = Question.query
    if quiz_session.subject != 'all':
        query = query.filter(Question.category == quiz_session.subject)
    
    # Exclude already asked questions in this session
    if asked_questions:
        query = query.filter(Question.id.notin_(asked_questions))
    
    # Get count and random question
    count = query.count()
    if count == 0:
        return None
    
    random_offset = random.randint(0, count - 1)
    return query.offset(random_offset).first()

def get_user_streak(user_id):
    """Calculate current correct answer streak"""
    progress = UserProgress.query.filter_by(user_id=user_id).order_by(UserProgress.timestamp.desc()).all()
    
    streak = 0
    for p in progress:
        if p.answered_correctly:
            streak += 1
        else:
            break
    
    return streak

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True)