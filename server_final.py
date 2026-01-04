import socket
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from datetime import datetime

class MessagingServer:
    def __init__(self, host='localhost', port=9998):
        self.host = host
        self.port = port
        self.server_socket = None
        self.clients = {}
        self.running = False
        
        self.window = tk.Tk()
        self.window.title("Messaging Server Control Panel")
        self.window.geometry("750x750")
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.setup_gui()
        
    def setup_gui(self):
        # Title
        title_label = tk.Label(self.window, text="Messaging Server Control Panel", 
                               font=("Arial", 18, "bold"), bg="#2C3E50", fg="white", pady=15)
        title_label.pack(fill=tk.X)
        
        # Server info frame
        info_frame = tk.Frame(self.window, bg="#ECF0F1", pady=12, relief=tk.RAISED, bd=2)
        info_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(info_frame, text=f"Server: {self.host}:{self.port}", 
                font=("Courier", 12, "bold"), bg="#ECF0F1", fg="#2C3E50").pack()
        
        self.status_label = tk.Label(info_frame, text="Status: OFFLINE", 
                                     font=("Arial", 13, "bold"), fg="#E74C3C", bg="#ECF0F1")
        self.status_label.pack(pady=5)
        
        self.clients_label = tk.Label(info_frame, text="Connected Users: 0", 
                                      font=("Arial", 12, "bold"), bg="#ECF0F1", fg="#34495E")
        self.clients_label.pack()
        
        # Control buttons - NO EMOJIS, just text
        button_frame = tk.Frame(self.window, bg="white", pady=15)
        button_frame.pack(fill=tk.X, padx=15)
        
        self.start_button = tk.Button(button_frame, text="START SERVER", 
                                      command=self.start_server, 
                                      bg="#27AE60", 
                                      fg="white", font=("Arial", 14, "bold"), 
                                      width=18, padx=10, pady=12, 
                                      relief=tk.RAISED, bd=4, cursor="hand2",
                                      disabledforeground="black",  # BLACK when disabled
                                      activebackground="#229954", activeforeground="white")
        self.start_button.pack(side=tk.LEFT, padx=10, expand=True)
        
        self.stop_button = tk.Button(button_frame, text="STOP SERVER", 
                                     command=self.stop_server, 
                                     bg="#E74C3C", 
                                     fg="white", font=("Arial", 14, "bold"), 
                                     width=18, padx=10, pady=12, state='disabled',
                                     relief=tk.RAISED, bd=4, cursor="hand2",
                                     disabledforeground="black",  # BLACK when disabled
                                     activebackground="#C0392B", activeforeground="white")
        self.stop_button.pack(side=tk.LEFT, padx=10, expand=True)
        
        # Admin broadcast section 
        broadcast_frame = tk.Frame(self.window, bg="#3498DB", pady=15, relief=tk.RAISED, bd=3)
        broadcast_frame.pack(fill=tk.X, padx=15, pady=10)
        
        tk.Label(broadcast_frame, text="BROADCAST MESSAGE TO ALL USERS", 
                font=("Arial", 12, "bold"), bg="#3498DB", fg="white").pack(pady=5)
        
        input_container = tk.Frame(broadcast_frame, bg="#3498DB")
        input_container.pack(fill=tk.X, padx=15, pady=8)
        
        self.admin_message_entry = tk.Entry(input_container, font=("Arial", 13), 
                                           state='disabled', bg="white", relief=tk.SOLID, bd=2)
        self.admin_message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8)
        self.admin_message_entry.bind("<Return>", lambda e: self.send_admin_message())
        
        self.admin_send_button = tk.Button(input_container, text="SEND", 
                                          command=self.send_admin_message, 
                                          bg="#F39C12", 
                                          fg="white", font=("Arial", 13, "bold"), 
                                          width=12, pady=8, state='disabled', 
                                          relief=tk.RAISED, bd=3, cursor="hand2",
                                          disabledforeground="black",  # BLACK when disabled
                                          activebackground="#D68910", activeforeground="white")
        self.admin_send_button.pack(side=tk.LEFT, padx=12)
        
        # Activity Monitor
        tk.Label(self.window, text=">>> SERVER ACTIVITY MONITOR <<<", 
                font=("Arial", 13, "bold"), bg="#34495E", fg="white", pady=10).pack(fill=tk.X)
        
        self.chat_display = scrolledtext.ScrolledText(
            self.window, wrap=tk.WORD, state='disabled', 
            font=("Courier", 10), bg="#1E1E1E", fg="#00FF00", height=20
        )
        self.chat_display.pack(padx=15, pady=10, fill=tk.BOTH, expand=True)
        
        # Configure text tags
        self.chat_display.tag_config("connect", foreground="#00FF41", font=("Courier", 10, "bold"))
        self.chat_display.tag_config("disconnect", foreground="#FF5252", font=("Courier", 10, "bold"))
        self.chat_display.tag_config("message", foreground="#FFD93D")
        self.chat_display.tag_config("admin", foreground="#6BCAFF", font=("Courier", 10, "bold"))
        self.chat_display.tag_config("system", foreground="#CCCCCC")
        
        # macOS fixes
        self.window.lift()
        self.window.attributes('-topmost', True)
        self.window.after_idle(self.window.attributes, '-topmost', False)
        
    def log_message(self, message, tag=None):
        self.chat_display.config(state='normal')
        timestamp = datetime.now().strftime("%H:%M:%S")
        if tag:
            self.chat_display.insert(tk.END, f"[{timestamp}] {message}\n", tag)
        else:
            self.chat_display.insert(tk.END, f"[{timestamp}] {message}\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state='disabled')
    
    def send_admin_message(self):
        message = self.admin_message_entry.get().strip()
        
        if not message:
            return
            
        if not self.running:
            messagebox.showwarning("Warning", "Server is not running!")
            return
            
        if len(self.clients) == 0:
            messagebox.showinfo("Info", "No users connected!")
            return
        
        try:
            admin_message = f"ADMIN: {message}"
            self.broadcast_to_all(admin_message)
            self.log_message(f">>> ADMIN BROADCAST: {message}", "admin")
            self.admin_message_entry.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send: {str(e)}")
    
    def broadcast_to_all(self, message):
        disconnected = []
        for client_socket in list(self.clients.keys()):
            try:
                client_socket.send(message.encode('utf-8'))
            except:
                disconnected.append(client_socket)
        
        for client_socket in disconnected:
            if client_socket in self.clients:
                username = self.clients[client_socket]
                del self.clients[client_socket]
                self.log_message(f"[X] {username} disconnected (error)", "disconnect")
                self.update_client_count()
        
    def start_server(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            
            self.running = True
            self.status_label.config(text="Status: ONLINE", fg="#27AE60")
            self.start_button.config(state='disabled')
            self.stop_button.config(state='normal')
            self.admin_message_entry.config(state='normal')
            self.admin_send_button.config(state='normal')
            
            self.log_message("=" * 70, "system")
            self.log_message(">>> SERVER STARTED SUCCESSFULLY <<<", "connect")
            self.log_message(f"Listening on {self.host}:{self.port}", "system")
            self.log_message("=" * 70, "system")
            
            accept_thread = threading.Thread(target=self.accept_clients, daemon=True)
            accept_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to start: {str(e)}")
            self.log_message(f"[X] ERROR: {str(e)}", "disconnect")
            
    def accept_clients(self):
        while self.running:
            try:
                self.server_socket.settimeout(1.0)
                try:
                    client_socket, address = self.server_socket.accept()
                    client_thread = threading.Thread(
                        target=self.handle_client, 
                        args=(client_socket, address),
                        daemon=True
                    )
                    client_thread.start()
                except socket.timeout:
                    continue
            except Exception as e:
                if self.running:
                    self.log_message(f"[X] Error: {str(e)}", "disconnect")
                    
    def handle_client(self, client_socket, address):
        username = None
        try:
            username = client_socket.recv(1024).decode('utf-8')
            self.clients[client_socket] = username
            
            self.log_message(f"[+] USER CONNECTED: {username} from {address[0]}:{address[1]}", "connect")
            self.update_client_count()
            
            welcome_msg = f"SERVER: Welcome to the chat, {username}!"
            client_socket.send(welcome_msg.encode('utf-8'))
            self.broadcast(f"SERVER: {username} joined the chat!", client_socket)
            
            while self.running:
                try:
                    message = client_socket.recv(1024).decode('utf-8')
                    if message:
                        self.log_message(f"[MSG] {username}: {message}", "message")
                        self.broadcast(f"{username}: {message}", client_socket)
                    else:
                        break
                except:
                    break
                    
        except Exception as e:
            self.log_message(f"[X] Error: {str(e)}", "disconnect")
        finally:
            if client_socket in self.clients:
                username = self.clients[client_socket]
                del self.clients[client_socket]
                self.log_message(f"[-] USER DISCONNECTED: {username}", "disconnect")
                self.broadcast(f"SERVER: {username} left the chat!", None)
                self.update_client_count()
            client_socket.close()
            
    def broadcast(self, message, sender_socket):
        for client_socket in list(self.clients.keys()):
            if client_socket != sender_socket:
                try:
                    client_socket.send(message.encode('utf-8'))
                except:
                    pass
                    
    def update_client_count(self):
        count = len(self.clients)
        self.clients_label.config(text=f"Connected Users: {count}")
        if count > 0:
            users = ", ".join(self.clients.values())
            self.log_message(f"[INFO] Active Users: {users}", "system")
        
    def stop_server(self):
        self.running = False
        
        for client_socket in list(self.clients.keys()):
            try:
                client_socket.send("SERVER: Server shutting down!".encode('utf-8'))
                client_socket.close()
            except:
                pass
        self.clients.clear()
        
        if self.server_socket:
            self.server_socket.close()
            
        self.status_label.config(text="Status: OFFLINE", fg="#E74C3C")
        self.start_button.config(state='normal')
        self.stop_button.config(state='disabled')
        self.admin_message_entry.config(state='disabled')
        self.admin_send_button.config(state='disabled')
        self.update_client_count()
        
        self.log_message("=" * 70, "system")
        self.log_message(">>> SERVER STOPPED <<<", "disconnect")
        self.log_message("=" * 70, "system")
        
    def on_closing(self):
        if self.running:
            if messagebox.askokcancel("Quit", "Server running. Stop and quit?"):
                self.stop_server()
                self.window.destroy()
        else:
            self.window.destroy()
            
    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    server = MessagingServer()
    server.run()
