import socket
import json
import tkinter as tk
from tkinter import messagebox, simpledialog
import traceback

class QuizClient:
    """
    GUI-based quiz client implementing user interface and server communication.
    GUI design follows Nielsen's usability heuristics (Nielsen, 1994).
    """
    
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        self.socket = None
        self.player_name = ""
        self.current_question_index = 0
        self.score = 0
        self.questions = []
        
        # Initialize main window
        self.root = tk.Tk()
        self.root.title("Multiplayer Quiz Game")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
    def connect_to_server(self):
        """Establishes connection to quiz server with error handling"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            return True
        except socket.error as e:
            messagebox.showerror("Connection Error", f"Could not connect to server:\n{e}\n\nPlease ensure the server is running.")
            return False
    
    def send_request(self, request):
        """Sends request to server and receives response"""
        try:
            if not self.socket:
                if not self.connect_to_server():
                    return None
            
            self.socket.send(json.dumps(request).encode('utf-8'))
            response = self.socket.recv(4096).decode('utf-8')
            return json.loads(response)
        except socket.error as e:
            messagebox.showerror("Network Error", f"Communication error: {e}")
            self.socket = None
            return None
        except json.JSONDecodeError:
            messagebox.showerror("Error", "Invalid response from server")
            return None
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error: {e}")
            return None
    
    def show_main_menu(self):
        """Displays main menu interface"""
        self.clear_window()
        
        # Reset window size
        self.root.geometry("600x500")
        
        # Title
        title = tk.Label(self.root, text="Welcome to the Quiz Game!", font=("Arial", 20, "bold"))
        title.pack(pady=50)
        
        # Menu buttons
        btn_new_game = tk.Button(self.root, text="Start New Game", width=20, height=2, 
                                  command=self.start_new_game, font=("Arial", 12))
        btn_new_game.pack(pady=10)
        
        btn_leaderboard = tk.Button(self.root, text="Display Leaderboard", width=20, height=2,
                                     command=self.show_leaderboard, font=("Arial", 12))
        btn_leaderboard.pack(pady=10)
        
        btn_add_question = tk.Button(self.root, text="Add New Question", width=20, height=2,
                                      command=self.show_add_question, font=("Arial", 12))
        btn_add_question.pack(pady=10)
        
        btn_manage_questions = tk.Button(self.root, text="Manage Questions", width=20, height=2,
                                         command=self.show_manage_questions, font=("Arial", 12))
        btn_manage_questions.pack(pady=10)
        
        btn_exit = tk.Button(self.root, text="Exit", width=20, height=2,
                            command=self.exit_application, font=("Arial", 12))
        btn_exit.pack(pady=10)
    
    def clear_window(self):
        """Clears all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def start_new_game(self):
        """Initiates new game session with player name input"""
        try:
            # Get player name using custom dialog
            self.player_name = simpledialog.askstring("Player Name", "Enter your name:", parent=self.root)
            
            if not self.player_name or self.player_name.strip() == "":
                messagebox.showwarning("Invalid Name", "Please enter a valid name.")
                return
            
            self.player_name = self.player_name.strip()
            
            # Fetch questions from server
            response = self.send_request({'action': 'get_questions'})
            
            if response and response.get('status') == 'success':
                self.questions = response.get('questions', [])
                
                if not self.questions:
                    messagebox.showwarning("No Questions", "No questions available. Please add questions first.")
                    return
                
                self.current_question_index = 0
                self.score = 0
                self.show_question()
            else:
                messagebox.showerror("Error", "Failed to load questions from server.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error starting game: {e}")
            traceback.print_exc()
    
    def show_question(self):
        """Displays current question with answer options"""
        if self.current_question_index >= len(self.questions):
            self.end_game()
            return
        
        self.clear_window()
        
        question = self.questions[self.current_question_index]
        
        # Question text
        q_text = tk.Label(self.root, text=question['question'], font=("Arial", 16, "bold"), wraplength=550)
        q_text.pack(pady=50)
        
        # Answer buttons
        options = [question['option1'], question['option2'], question['option3'], question['option4']]
        
        for i, option in enumerate(options, 1):
            btn = tk.Button(self.root, text=option, width=40, height=2,
                          command=lambda opt=i: self.check_answer(opt), font=("Arial", 11))
            btn.pack(pady=10)
    
    def check_answer(self, selected_option):
        """Validates answer and provides feedback"""
        question = self.questions[self.current_question_index]
        correct_answer = question['correct_answer']
        
        if selected_option == correct_answer:
            self.score += 1
            messagebox.showinfo("Feedback", "Correct!")
        else:
            messagebox.showinfo("Feedback", f"Wrong! Correct answer was option {correct_answer}.")
        
        self.current_question_index += 1
        self.show_question()
    
    def end_game(self):
        """Concludes game and saves score"""
        messagebox.showinfo("Game Over", f"Quiz completed!\n\nYour score: {self.score}/{len(self.questions)}")
        
        # Save score to server
        response = self.send_request({
            'action': 'save_score',
            'name': self.player_name,
            'score': self.score
        })
        
        if response and response.get('status') == 'success':
            print(f"Score saved for {self.player_name}: {self.score}")
        else:
            messagebox.showwarning("Warning", "Failed to save score to leaderboard.")
        
        self.show_main_menu()
    
    def show_leaderboard(self):
        """Displays top 10 scores from leaderboard"""
        try:
            response = self.send_request({'action': 'get_leaderboard'})
            
            if response and response.get('status') == 'success':
                leaderboard = response.get('leaderboard', [])
                
                if not leaderboard:
                    messagebox.showinfo("Leaderboard", "No scores yet!")
                    return
                
                # Format leaderboard text
                lb_text = "Top 10 Scores:\n\n"
                for i, entry in enumerate(leaderboard, 1):
                    lb_text += f"{i}. {entry['name']}: {entry['score']}\n"
                
                messagebox.showinfo("Leaderboard", lb_text)
            else:
                messagebox.showerror("Error", "Failed to retrieve leaderboard.")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error displaying leaderboard: {e}")
    
    def show_add_question(self):
        """Displays form for adding new question"""
        self.clear_window()
        
        # Make window scrollable if needed
        self.root.geometry("600x600")
        
        # Title
        title = tk.Label(self.root, text="Add a New Question", font=("Arial", 18, "bold"))
        title.pack(pady=10)
        
        # Question input
        tk.Label(self.root, text="Question", font=("Arial", 11)).pack(pady=3)
        entry_question = tk.Entry(self.root, width=60, font=("Arial", 10))
        entry_question.pack(pady=3)
        
        # Option inputs
        entries = []
        for i in range(1, 5):
            tk.Label(self.root, text=f"Option {i}", font=("Arial", 11)).pack(pady=3)
            entry = tk.Entry(self.root, width=60, font=("Arial", 10))
            entry.pack(pady=3)
            entries.append(entry)
        
        # Correct answer input
        tk.Label(self.root, text="Correct Option (1-4)", font=("Arial", 11)).pack(pady=3)
        entry_correct = tk.Entry(self.root, width=60, font=("Arial", 10))
        entry_correct.pack(pady=3)
        
        # Submit button
        btn_submit = tk.Button(self.root, text="Submit Question", width=20,
                              command=lambda: self.submit_question(entry_question, entries, entry_correct),
                              font=("Arial", 11))
        btn_submit.pack(pady=10)
        
        # Back button
        btn_back = tk.Button(self.root, text="Back to Menu", width=20,
                           command=self.show_main_menu, font=("Arial", 11))
        btn_back.pack(pady=5)
    
    def submit_question(self, entry_question, entries, entry_correct):
        """Validates and submits new question to server"""
        try:
            # Get values
            question = entry_question.get().strip()
            options = [e.get().strip() for e in entries]
            correct_answer = entry_correct.get().strip()
            
            # Validation
            if not question:
                messagebox.showerror("Validation Error", "Question cannot be empty.")
                return
            
            for i, opt in enumerate(options, 1):
                if not opt:
                    messagebox.showerror("Validation Error", f"Option {i} cannot be empty.")
                    return
            
            if not correct_answer.isdigit() or int(correct_answer) not in [1, 2, 3, 4]:
                messagebox.showerror("Validation Error", "Correct answer must be a number between 1 and 4.")
                return
            
            # Prepare data
            question_data = {
                'question': question,
                'option1': options[0],
                'option2': options[1],
                'option3': options[2],
                'option4': options[3],
                'correct_answer': correct_answer
            }
            
            # Send to server
            response = self.send_request({
                'action': 'add_question',
                'data': question_data
            })
            
            if response and response.get('status') == 'success':
                messagebox.showinfo("Success", "Question added successfully!\n\nReturning to main menu.")
                self.show_main_menu()
            else:
                msg = response.get('message', 'Unknown error') if response else 'No response from server'
                messagebox.showerror("Error", f"Failed to add question: {msg}")
                # Stay on the form so user can try again or click Back to Menu
                
        except Exception as e:
            messagebox.showerror("Error", f"Error submitting question: {e}")
            traceback.print_exc()
            # Stay on the form so user can try again or click Back to Menu
    
    def show_manage_questions(self):
        """Displays list of all questions with delete option"""
        try:
            # Get all questions from server
            response = self.send_request({'action': 'get_questions'})
            
            if not response or response.get('status') != 'success':
                messagebox.showerror("Error", "Failed to load questions from server.")
                return
            
            questions = response.get('questions', [])
            
            if not questions:
                messagebox.showinfo("No Questions", "No questions available.")
                return
            
            self.clear_window()
            self.root.geometry("700x600")
            
            # Title
            title = tk.Label(self.root, text="Manage Questions", font=("Arial", 18, "bold"))
            title.pack(pady=10)
            
            # Create a frame with scrollbar for questions list
            list_frame = tk.Frame(self.root)
            list_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
            
            # Scrollbar
            scrollbar = tk.Scrollbar(list_frame)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Canvas for scrolling
            canvas = tk.Canvas(list_frame, yscrollcommand=scrollbar.set)
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.config(command=canvas.yview)
            
            # Frame inside canvas
            questions_frame = tk.Frame(canvas)
            canvas.create_window((0, 0), window=questions_frame, anchor='nw')
            
            # Display each question with delete button
            for i, question in enumerate(questions, 1):
                # Question container
                q_frame = tk.Frame(questions_frame, relief=tk.RIDGE, borderwidth=2, bg='#f0f0f0')
                q_frame.pack(pady=5, padx=5, fill=tk.X)
                
                # Question text (truncated if too long)
                q_text = question['question']
                if len(q_text) > 60:
                    q_text = q_text[:60] + "..."
                
                label = tk.Label(q_frame, text=f"{i}. {q_text}", 
                               font=("Arial", 10), bg='#f0f0f0', anchor='w')
                label.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.X, expand=True)
                
                # Delete button
                btn_delete = tk.Button(q_frame, text="Delete", width=10,
                                      command=lambda q_id=question['id']: self.delete_question(q_id),
                                      font=("Arial", 9), bg="#f44336", fg="white")
                btn_delete.pack(side=tk.RIGHT, padx=10, pady=5)
            
            # Update scroll region
            questions_frame.update_idletasks()
            canvas.config(scrollregion=canvas.bbox('all'))
            
            # Back button at bottom
            btn_back = tk.Button(self.root, text="Back to Menu", width=20,
                               command=self.show_main_menu, font=("Arial", 11))
            btn_back.pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error displaying questions: {e}")
            traceback.print_exc()
    
    def delete_question(self, question_id):
        """Deletes a question after confirmation"""
        try:
            print(f"Client: Attempting to delete question ID: {question_id}")
            
            # Confirm deletion
            confirm = messagebox.askyesno("Confirm Delete", 
                                         "Are you sure you want to delete this question?\n\nThis cannot be undone.")
            
            if not confirm:
                print("Client: User cancelled deletion")
                return
            
            # Send delete request to server
            print(f"Client: Sending delete request for question ID: {question_id}")
            response = self.send_request({
                'action': 'delete_question',
                'question_id': question_id
            })
            
            print(f"Client: Received response: {response}")
            
            if response and response.get('status') == 'success':
                messagebox.showinfo("Success", "Question deleted successfully!")
                # Refresh the manage questions view
                self.show_manage_questions()
            else:
                msg = response.get('message', 'Unknown error') if response else 'No response from server'
                messagebox.showerror("Error", f"Failed to delete question: {msg}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error deleting question: {e}")
            print(f"Client: Exception during delete: {e}")
            traceback.print_exc()
    
    def exit_application(self):
        """Closes application and cleans up resources"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Starts the client application"""
        self.show_main_menu()
        self.root.protocol("WM_DELETE_WINDOW", self.exit_application)
        self.root.mainloop()

if __name__ == "__main__":
    client = QuizClient()
    client.run()