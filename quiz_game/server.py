import socket
import threading
import sqlite3
import json
import traceback

class QuizServer:
    """
    Multi-threaded quiz server implementing concurrent client handling.
    Based on Stevens et al. (2004) network programming principles.
    """
    
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        self.server_socket = None
        self.db_lock = threading.Lock()
        
    def get_db_connection(self):
        """Returns a new database connection (thread-safe approach)"""
        try:
            conn = sqlite3.connect('quiz_game.db', check_same_thread=False)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            print(f"Database connection error: {e}")
            return None
    
    def get_all_questions(self):
        """Retrieves all questions from database with error handling"""
        try:
            with self.db_lock:
                conn = self.get_db_connection()
                if not conn:
                    return []
                
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM Questions')
                questions = cursor.fetchall()
                conn.close()
                
                return [dict(q) for q in questions]
        except Exception as e:
            print(f"Error fetching questions: {e}")
            return []
    
    def add_question(self, question_data):
        """Adds new question to database with validation"""
        try:
            required_fields = ['question', 'option1', 'option2', 'option3', 'option4', 'correct_answer']
            for field in required_fields:
                if field not in question_data or not question_data[field]:
                    return {'success': False, 'message': f'Missing or empty field: {field}'}
            
            correct_ans = int(question_data['correct_answer'])
            if correct_ans < 1 or correct_ans > 4:
                return {'success': False, 'message': 'Correct answer must be between 1 and 4'}
            
            with self.db_lock:
                conn = self.get_db_connection()
                if not conn:
                    return {'success': False, 'message': 'Database connection failed'}
                
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO Questions (question, option1, option2, option3, option4, correct_answer)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    question_data['question'],
                    question_data['option1'],
                    question_data['option2'],
                    question_data['option3'],
                    question_data['option4'],
                    correct_ans
                ))
                conn.commit()
                conn.close()
                
            return {'success': True, 'message': 'Question added successfully'}
        except ValueError:
            return {'success': False, 'message': 'Invalid correct answer format'}
        except Exception as e:
            print(f"Error adding question: {e}")
            return {'success': False, 'message': f'Error: {str(e)}'}
    
    def delete_question(self, question_id):
        """Deletes a question from the database"""
        try:
            print(f"Attempting to delete question with ID: {question_id}")
            
            with self.db_lock:
                conn = self.get_db_connection()
                if not conn:
                    print("Database connection failed")
                    return {'success': False, 'message': 'Database connection failed'}
                
                cursor = conn.cursor()
                
                cursor.execute('SELECT id FROM Questions WHERE id = ?', (question_id,))
                result = cursor.fetchone()
                
                if not result:
                    print(f"Question ID {question_id} not found")
                    conn.close()
                    return {'success': False, 'message': 'Question not found'}
                
                print(f"Found question ID {question_id}, deleting...")
                
                cursor.execute('DELETE FROM Questions WHERE id = ?', (question_id,))
                conn.commit()
                
                cursor.execute('SELECT COUNT(*) FROM Questions')
                count = cursor.fetchone()[0]
                print(f"Question deleted. Remaining questions: {count}")
                
                conn.close()
                
            return {'success': True, 'message': 'Question deleted successfully'}
        except Exception as e:
            print(f"Error deleting question: {e}")
            traceback.print_exc()
            return {'success': False, 'message': f'Error: {str(e)}'}
    
    def save_score(self, name, score):
        """Saves player score to leaderboard"""
        try:
            with self.db_lock:
                conn = self.get_db_connection()
                if not conn:
                    return {'success': False}
                
                cursor = conn.cursor()
                cursor.execute('INSERT INTO Leaderboard (name, score) VALUES (?, ?)', (name, score))
                conn.commit()
                conn.close()
                
            return {'success': True}
        except Exception as e:
            print(f"Error saving score: {e}")
            return {'success': False, 'message': str(e)}
    
    def get_leaderboard(self):
        """Retrieves top 10 scores from leaderboard"""
        try:
            with self.db_lock:
                conn = self.get_db_connection()
                if not conn:
                    return []
                
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT name, score FROM Leaderboard 
                    ORDER BY score DESC, timestamp ASC 
                    LIMIT 10
                ''')
                leaderboard = cursor.fetchall()
                conn.close()
                
            return [{'name': row[0], 'score': row[1]} for row in leaderboard]
        except Exception as e:
            print(f"Error fetching leaderboard: {e}")
            return []
    
    def handle_client(self, client_socket, address):
        """Handles individual client connections"""
        print(f"New connection from {address}")
        
        try:
            while True:
                data = client_socket.recv(4096).decode('utf-8')
                
                if not data:
                    break
                
                print(f"Received: {data[:100]}...")
                request = json.loads(data)
                action = request.get('action')
                print(f"Action: {action}")
                
                if action == 'get_questions':
                    questions = self.get_all_questions()
                    response = {'status': 'success', 'questions': questions}
                
                elif action == 'add_question':
                    result = self.add_question(request.get('data', {}))
                    response = {'status': 'success' if result['success'] else 'error', 'message': result.get('message', '')}
                
                elif action == 'delete_question':
                    question_id = request.get('question_id')
                    print(f"Delete request for ID: {question_id}")
                    if question_id is None:
                        response = {'status': 'error', 'message': 'No question ID provided'}
                    else:
                        result = self.delete_question(question_id)
                        response = {'status': 'success' if result['success'] else 'error', 'message': result.get('message', '')}
                
                elif action == 'save_score':
                    name = request.get('name', 'Unknown')
                    score = request.get('score', 0)
                    result = self.save_score(name, score)
                    response = {'status': 'success' if result['success'] else 'error'}
                
                elif action == 'get_leaderboard':
                    leaderboard = self.get_leaderboard()
                    response = {'status': 'success', 'leaderboard': leaderboard}
                
                else:
                    print(f"UNKNOWN ACTION: {action}")
                    response = {'status': 'error', 'message': 'Unknown action'}
                
                print(f"Response: {response}")
                client_socket.send(json.dumps(response).encode('utf-8'))
                
        except json.JSONDecodeError:
            print(f"Invalid JSON from {address}")
        except Exception as e:
            print(f"Error handling client {address}: {e}")
            traceback.print_exc()
        finally:
            client_socket.close()
            print(f"Connection closed: {address}")
    
    def start(self):
        """Starts the server"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            print(f"[SERVER STARTED] Listening on {self.host}:{self.port}")
            
            while True:
                client_socket, address = self.server_socket.accept()
                
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address),
                    daemon=True
                )
                client_thread.start()
                print(f"Active connections: {threading.active_count() - 1}")
                
        except KeyboardInterrupt:
            print("\n[SERVER SHUTDOWN] Closing server...")
        except Exception as e:
            print(f"Server error: {e}")
            traceback.print_exc()
        finally:
            if self.server_socket:
                self.server_socket.close()

if __name__ == "__main__":
    server = QuizServer()
    server.start()