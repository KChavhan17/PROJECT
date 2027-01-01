# AI Chatbot (Django + Gemini)

Session-based AI chatbot built with Django and the Google Gemini API, storing chat history in SQLite.

## Setup & Run

cd D:\Internship\ai_chatbot
python -m venv venv
venv\Scripts\activate
pip install django google-genai python-dotenv

Create .env in ai_chatbot/ (do not commit):

GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite

python manage.py makemigrations chatbot
python manage.py migrate
python manage.py runserver

Open http://127.0.0.1:8000/.