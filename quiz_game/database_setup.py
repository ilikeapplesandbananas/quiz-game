import sqlite3
import os

def create_database():
    """
    Creates and initializes the quiz database with required tables.
    Implements proper database schema design as per Date (2004).
    """
    try:
        # Remove existing database if present
        if os.path.exists('quiz_game.db'):
            os.remove('quiz_game.db')
            print("Existing database removed.")
        
        # Establish connection
        conn = sqlite3.connect('quiz_game.db')
        cursor = conn.cursor()
        
        # Create Questions table with proper constraints
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                option1 TEXT NOT NULL,
                option2 TEXT NOT NULL,
                option3 TEXT NOT NULL,
                option4 TEXT NOT NULL,
                correct_answer INTEGER NOT NULL CHECK(correct_answer BETWEEN 1 AND 4)
            )
        ''')
        
        # Create Leaderboard table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Leaderboard (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                score INTEGER NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Populate with sample questions (Sommerville, 2016)
        sample_questions = [
            ("What is the capital of France?", "Berlin", "London", "Paris", "Rome", 3),
            ("Which planet is known as the Red Planet?", "Venus", "Mars", "Jupiter", "Saturn", 2),
            ("What is 2 + 2?", "3", "4", "5", "6", 2),
            ("Who wrote 'Romeo and Juliet'?", "Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain", 2),
            ("What is the largest ocean on Earth?", "Atlantic", "Indian", "Arctic", "Pacific", 4)
        ]
        
        cursor.executemany('''
            INSERT INTO Questions (question, option1, option2, option3, option4, correct_answer)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_questions)
        
        # Add sample leaderboard entries for testing
        sample_scores = [
            ("Alice", 5),
            ("Bob", 4),
            ("Charlie", 3)
        ]
        
        cursor.executemany('''
            INSERT INTO Leaderboard (name, score)
            VALUES (?, ?)
        ''', sample_scores)
        
        conn.commit()
        print("Quiz database created and populated with sample questions.")
        print(f"Total questions added: {len(sample_questions)}")
        
        # Verify table creation
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f"Tables created: {[table[0] for table in tables]}")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        raise
    except Exception as e:
        print(f"Unexpected error: {e}")
        raise

if __name__ == "__main__":
    create_database()