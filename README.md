# Multiplayer Quiz Game

A simple client/server quiz application using Python sockets, SQLite, and a Tkinter GUI. The server manages question storage and scoring, while the desktop client provides a user-friendly interface for players and quiz administrators.

## Features

- Multi-threaded TCP server that handles multiple concurrent clients.
- SQLite database with questions and leaderboard tables.
- GUI client for playing quizzes, viewing the leaderboard, adding questions, and deleting questions.
- Thread-safe database operations and validation for question management.

## Project Structure

- `quiz_game/server.py` &mdash; quiz server with request handlers for questions, scoring, and leaderboard retrieval.
- `quiz_game/client.py` &mdash; Tkinter-based client application that communicates with the server.
- `quiz_game/database_setup.py` &mdash; utility script to (re)create the SQLite database with sample data.

## Prerequisites

- Python 3.9 or later.
- Tkinter library (ships with standard Python builds on Windows and macOS; install via your package manager on many Linux distros).

## Getting Started

1. (Optional) Create and activate a virtual environment.
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt  # if you export one later
   ```
   There are no third-party packages today, but a requirements file keeps future dependencies organized.
3. Initialize the database with sample questions:
   ```bash
   python quiz_game/database_setup.py
   ```
4. Start the quiz server:
   ```bash
   python quiz_game/server.py
   ```
5. In another terminal, launch the client GUI:
   ```bash
   python quiz_game/client.py
   ```
6. Connect multiple clients to the same server host/port to play together.

## Server API Overview

The client communicates with the server using JSON messages over TCP. Key actions include:

- `get_questions`: fetch all quiz questions.
- `add_question`: submit a new question; requires question text, four options, and the correct option index (1-4).
- `delete_question`: remove a question by its database ID.
- `save_score`: persist the player name and score to the leaderboard.
- `get_leaderboard`: retrieve the top 10 scores.

## Troubleshooting

- **Cannot connect to server**: ensure `server.py` is running and that the host/port in `client.py` match the server.
- **Database errors**: rerun `database_setup.py` to recreate `quiz_game.db` with valid schema and sample data.
- **Tkinter missing**: install the Tk GUI toolkit for your platform (e.g., `sudo apt install python3-tk` on Ubuntu).

## Next Steps

- Package dependencies into `requirements.txt` for easier setup.
- Wrap the server in a service/daemon or Docker container for deployment.
- Add authentication or web front-end for broader accessibility.
