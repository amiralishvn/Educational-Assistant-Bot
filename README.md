# Educational Assistant Bot

A Persian-language Telegram bot designed to help university students organize their academic activities, manage courses, and keep track of important deadlines.

This project was developed by applying Python programming concepts to a practical academic management application.

## Features

- **Student Registration:** Register student information, including full name and current semester.
- **Course Management:** Add, view, edit, and delete academic courses.
- **Academic Event Management:** Register and manage exams and assignments associated with courses.
- **Deadline Tracking:** View registered academic events and their dates.
- **Automated Reminders:** Receive Telegram notifications about upcoming academic deadlines.
- **Jalali Calendar Support:** Use the Persian (Jalali) calendar for academic dates.
- **Database Management:** Store student, course, academic event, and reminder information using SQLite.
- **Persian Interface:** All bot menus and user interactions are in Persian.

## Technologies Used

- **Python** – Main programming language
- **python-telegram-bot** – Telegram Bot API integration
- **SQLite** – Database management
- **python-dotenv** – Environment variable management
- **jdatetime** – Jalali calendar support
- **APScheduler** – Scheduled reminder functionality

## Project Structure

```text
Educational-Assistant-Bot/
│
├── main.py
├── database.py
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/amiralishvn/Educational-Assistant-Bot.git
cd Educational-Assistant-Bot
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment:

**Windows:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project's root directory.

Use `.env.example` as a reference:

```env
BOT_TOKEN=your_telegram_bot_token_here
```

Replace the placeholder with your own Telegram Bot API token.

**Important:** Keep your actual `.env` file private. Never publish your bot token or other sensitive information in a public repository.

### 5. Run the Bot

```bash
python main.py
```

Once successfully connected to Telegram, the bot will start running.

## Database

The project uses SQLite to store student information, courses, academic events, and reminder records.

The database file is created locally when the application initializes. It is intentionally excluded from the repository to protect user data.

## Developer

**Amirali Shahvaranian**

B.Sc. Student in Industrial Engineering  
Sharif University of Technology – International Campus, Kish Island

## License

This project is available for educational and portfolio purposes.