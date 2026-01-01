# Mini Study/Quiz Chatbot

A web-based chatbot that helps users practice various subjects through interactive quizzes with immediate feedback and progress tracking.

## Features

- **Interactive Quiz Interface**: Clean, responsive web interface for taking quizzes
- **Multiple Question Types**: Supports both multiple-choice and true/false questions
- **Subject Selection**: Choose from Math, History, Science, Geography, or All Subjects
- **Customizable Quiz Length**: Set quiz length from 5 to 20 questions
- **Progress Tracking**: Keeps track of user scores, accuracy, and question history
- **Random Question Selection**: Questions are randomly selected from the database
- **Immediate Feedback**: Provides instant feedback with explanations for answers
- **Quiz Progress Bar**: Visual progress indicator showing quiz completion
- **Quiz Completion Summary**: Final score and accuracy display when quiz ends
- **User Persistence**: User progress is saved between sessions

## Technologies Used

- **Backend**: Python with Flask framework
- **Database**: SQLite for storing questions and user data
- **Frontend**: HTML, CSS, and JavaScript with responsive design
- **Architecture**: RESTful API design

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd mini-study-quiz-chatbot
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Open your browser** and navigate to `http://localhost:5000`

## Project Structure

```
mini-study-quiz-chatbot/
├── app.py              # Main Flask application
├── requirements.txt    # Python dependencies
├── README.md          # This file
└── templates/
    └── index.html     # Web interface template
```

## Database Schema

The application uses three main database tables:

1. **User**: Stores user information and overall statistics
2. **Question**: Contains quiz questions with their answers and explanations
3. **UserProgress**: Tracks individual question attempts and results

## API Endpoints

- `POST /api/start_quiz` - Start a new quiz session (supports subject and quiz length parameters)
- `POST /api/submit_answer` - Submit an answer to a question
- `GET /api/get_progress` - Get user progress and statistics

## Sample Questions

The application comes pre-loaded with sample questions in these categories:
- Math (arithmetic, prime numbers, square roots)
- History (World War II, Julius Caesar)
- Science (chemical symbols, boiling points)
- Geography (capitals, longest rivers)

## Adding New Questions

You can add new questions by modifying the `init_db()` function in `app.py` or by creating a separate script to populate the database.

## Customization

- **Themes**: Modify the CSS in `templates/index.html` to change the appearance
- **Question Categories**: Add new categories by extending the sample questions
- **Scoring System**: Adjust the scoring logic in the `submit_answer` route

## Future Enhancements

- Telegram Bot integration
- Additional question types (fill-in-the-blank, matching)
- Leaderboards and social features
- Admin interface for question management
- Mobile app version

## How to Use

1. Run `python app.py` to start the server
2. Open `http://localhost:5000` in your browser
3. Click "Start Quiz" to configure your quiz
4. Select your preferred subject (Math, History, Science, Geography, or All)
5. Choose the number of questions (5-20) using the slider
6. Enter your name and begin the quiz
7. Answer questions and receive immediate feedback with explanations
8. Track your progress with the score dashboard and progress bar
9. View your final score and accuracy when the quiz completes
10. Restart with different settings or return to the main menu

## License

This project is open source and available under the MIT License.