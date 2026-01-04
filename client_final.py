import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
from datetime import datetime

class ChatClient:
    def __init__(self, host='localhost', port=9998):
        self.host = host
        self.port = port
        self.client_socket = None
        self.username = None
        self.connected = False
        self.receiving = False
        
        # GUI Setup
        self.window = tk.Tk()
        self.window.title("Messaging Chat")
        self.window.geometry("450x600")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.setup_gui()
        
    def setup_gui(self):
        # Title - Messaging style
        title_label = tk.Label(self.window, text="Messaging Chat", 
                               font=("Arial", 16, "bold"), bg="#075E54", fg="white", pady=12)
        title_label.pack(fill=tk.X)
        
        # Status bar
        status_frame = tk.Frame(self.window, bg="#128C7E", pady=5)
        status_frame.pack(fill=tk.X)
        
        self.status_label = tk.Label(status_frame, text="● Offline", 
                                     font=("Arial", 10, "bold"), fg="#FFFFFF", bg="#128C7E")
        self.status_label.pack()
        
        # Chat display area - Messaging background
        chat_frame = tk.Frame(self.window, bg="#E5DDD5")
        chat_frame.pack(padx=0, pady=0, fill=tk.BOTH, expand=True)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame, wrap=tk.WORD, state='disabled', 
            font=("Helvetica", 11), bg="#E5DDD5", relief=tk.FLAT, padx=10, pady=10
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Configure tags for Messaging-like messages
        self.chat_display.tag_config("sent", 
                                    background="#DCF8C6", 
                                    relief=tk.RAISED,
                                    borderwidth=1,
                                    foreground="#000000",
                                    font=("Helvetica", 11))
        self.chat_display.tag_config("received", 
                                    background="#FFFFFF", 
                                    relief=tk.RAISED,
                                    borderwidth=1,
                                    foreground="#000000",
                                    font=("Helvetica", 11))
        self.chat_display.tag_config("system", 
                                    foreground="#666666", 
                                    font=("Helvetica", 9, "italic"),
                                    justify='center')
        self.chat_display.tag_config("time", 
                                    foreground="#999999", 
                                    font=("Helvetica", 8))
        
        # Message input frame - Messaging style
        input_frame = tk.Frame(self.window, bg="#F0F0F0", pady=10)
        input_frame.pack(fill=tk.X, padx=0, pady=0)
        
        # Input container
        input_container = tk.Frame(input_frame, bg="#FFFFFF", relief=tk.SOLID, borderwidth=2)
        input_container.pack(fill=tk.X, padx=10)
        
        self.message_entry = tk.Entry(input_container, font=("Helvetica", 12), 
                                     state='disabled', bg="#FFFFFF", relief=tk.FLAT, bd=5)
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.message_entry.bind("<Return>", lambda e: self.send_message())
        
        # Send button - NO EMOJI, just text
        self.send_button = tk.Button(input_container, text="SEND", 
                                     command=self.send_message, 
                                     bg="#128C7E", 
                                     fg="white", 
                                     font=("Helvetica", 11, "bold"), 
                                     relief=tk.RAISED, bd=2, padx=20, pady=5, 
                                     state='disabled', cursor="hand2",
                                     disabledforeground="black",  # BLACK when disabled
                                     activebackground="#0E6B5E", activeforeground="white")
        self.send_button.pack(side=tk.LEFT, padx=5)
        
        # Connection buttons - NO EMOJIS, just text
        button_frame = tk.Frame(self.window, bg="#F0F0F0", pady=10)
        button_frame.pack(fill=tk.X, padx=10)
        
        self.connect_button = tk.Button(button_frame, text="CONNECT", 
                                        command=self.connect_to_server, 
                                        bg="#128C7E",  # Messaging green
                                        fg="white", 
                                        font=("Helvetica", 12, "bold"), 
                                        relief=tk.RAISED, bd=3, padx=20, pady=10,
                                        cursor="hand2",
                                        disabledforeground="black",  # BLACK when disabled
                                        activebackground="#0E6B5E", activeforeground="white")
        self.connect_button.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        self.disconnect_button = tk.Button(button_frame, text="DISCONNECT", 
                                           command=self.disconnect_from_server, 
                                           bg="#FF5252",  # Bright red
                                           fg="white", 
                                           font=("Helvetica", 12, "bold"), 
                                           relief=tk.RAISED, bd=3, padx=20, pady=10, 
                                           state='disabled', cursor="hand2",
                                           disabledforeground="black",  # BLACK when disabled
                                           activebackground="#CC0000", activeforeground="white")
        self.disconnect_button.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        # macOS specific fixes
        self.window.lift()
        self.window.attributes('-topmost', True)
        self.window.after_idle(self.window.attributes, '-topmost', False)
        
    def display_message(self, message):
        """Display message in Messaging style"""
        self.chat_display.config(state='normal')
        timestamp = datetime.now().strftime("%H:%M")
        
        # System messages (joined, left, etc.)
        if message.startswith("SERVER:") or message.startswith("SYSTEM:"):
            msg_text = message.replace("SERVER:", "").replace("SYSTEM:", "").strip()
            self.chat_display.insert(tk.END, "\n")
            self.chat_display.insert(tk.END, f"          {msg_text}          \n", "system")
            self.chat_display.insert(tk.END, "\n")
        
        # Admin/Broadcast messages
        elif message.startswith("ADMIN:"):
            msg_text = message.replace("ADMIN:", "").strip()
            self.chat_display.insert(tk.END, "\n")
            self.chat_display.insert(tk.END, f">>> Admin: {msg_text}\n", "received")
            self.chat_display.insert(tk.END, f"    {timestamp}\n", "time")
        
        # My own messages
        elif ":" in message and message.split(":")[0].strip() == self.username:
            msg_text = message.split(":", 1)[1].strip()
            self.chat_display.insert(tk.END, "\n")
            self.chat_display.insert(tk.END, f"                    You: {msg_text}\n", "sent")
            self.chat_display.insert(tk.END, f"                               {timestamp}\n", "time")
        
        # Other users' messages
        elif ":" in message:
            parts = message.split(":", 1)
            sender = parts[0].strip()
            msg_text = parts[1].strip() if len(parts) > 1 else ""
            self.chat_display.insert(tk.END, "\n")
            self.chat_display.insert(tk.END, f"{sender}: {msg_text}\n", "received")
            self.chat_display.insert(tk.END, f"    {timestamp}\n", "time")
        
        else:
            self.chat_display.insert(tk.END, f"{message}\n")
            
        self.chat_display.see(tk.END)
        self.chat_display.config(state='disabled')
        
    def connect_to_server(self):
        """Connect to the chat server"""
        self.username = simpledialog.askstring("Enter Chat", "Choose your username:", 
                                               parent=self.window)
        
        if not self.username:
            messagebox.showwarning("Warning", "Username is required!")
            return
            
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            
            self.client_socket.send(self.username.encode('utf-8'))
            
            self.connected = True
            self.receiving = True
            
            self.status_label.config(text=f"● Online as {self.username}")
            self.window.title(f"Messaging - {self.username}")
            self.connect_button.config(state='disabled')
            self.disconnect_button.config(state='normal')
            self.message_entry.config(state='normal')
            self.send_button.config(state='normal')
            self.message_entry.focus()
            
            receive_thread = threading.Thread(target=self.receive_messages, daemon=True)
            receive_thread.start()
            
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect: {str(e)}")
            self.connected = False
            
    def receive_messages(self):
        """Receive messages from the server"""
        while self.receiving and self.connected:
            try:
                message = self.client_socket.recv(1024).decode('utf-8')
                if message:
                    self.display_message(message)
                else:
                    break
            except:
                if self.receiving:
                    self.display_message("SYSTEM: Connection lost")
                break
                
        if self.connected:
            self.disconnect_from_server()
            
    def send_message(self):
        """Send message to the server"""
        message = self.message_entry.get().strip()
        
        if not message:
            return
            
        if not self.connected:
            messagebox.showwarning("Warning", "Not connected to chat!")
            return
            
        try:
            self.client_socket.send(message.encode('utf-8'))
            self.display_message(f"{self.username}: {message}")
            self.message_entry.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send message: {str(e)}")
            self.disconnect_from_server()
            
    def disconnect_from_server(self):
        """Disconnect from the server"""
        self.receiving = False
        self.connected = False
        
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
                
        self.status_label.config(text="● Offline")
        self.window.title("Messaging Chat")
        self.connect_button.config(state='normal')
        self.disconnect_button.config(state='disabled')
        self.message_entry.config(state='disabled')
        self.send_button.config(state='disabled')
        
        self.display_message("SYSTEM: Disconnected from chat")
        
    def on_closing(self):
        """Handle window closing"""
        if self.connected:
            if messagebox.askokcancel("Quit", "Leave the chat?"):
                self.disconnect_from_server()
                self.window.destroy()
        else:
            self.window.destroy()
            
    def run(self):
        """Run the client GUI"""
        self.window.mainloop()

if __name__ == "__main__":
    client = ChatClient()
    client.run()
