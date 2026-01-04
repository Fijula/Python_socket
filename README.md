# Messaging-like Chat Application

A complete chat application with GUI built using Python, sockets, and Tkinter. This application mimics basic Messaging functionality with a server-client architecture.

## Features

### Server Features

- ✓ GUI-based chat server
- ✓ Support for multiple simultaneous clients
- ✓ Real-time message broadcasting
- ✓ Connected clients counter
- ✓ Message logging with timestamps
- ✓ Start/Stop server controls
- ✓ Automatic client notifications (join/leave)

### Client Features

- ✓ GUI-based chat client
- ✓ Username-based identification
- ✓ Real-time message sending/receiving
- ✓ Message history display with timestamps
- ✓ Connection status indicator
- ✓ Color-coded messages (sent vs received)
- ✓ Enter key to send messages
- ✓ Connect/Disconnect controls

## Requirements

```bash
Python 3.x
tkinter (usually comes with Python)
```

## How to Run

### Step 1: Start the Server

```bash
python python_socket/chat_server.py
```

1. The server window will open
2. Click the "Start Server" button
3. Server will start listening on `localhost:9998`
4. Keep this window open

### Step 2: Start Client(s)

```bash
python python_socket/chat_client.py
```

1. The client window will open
2. Click the "Connect" button
3. Enter your username when prompted
4. Start chatting!

**Note:** You can run multiple client instances to simulate multiple users chatting.

## Usage Instructions

### Server Side

1. **Start Server**: Click "Start Server" to begin accepting connections
2. **Monitor Activity**: Watch the chat display for client connections and messages
3. **Stop Server**: Click "Stop Server" to disconnect all clients and stop the server
4. **Close**: Close the window (will prompt if server is running)

### Client Side

1. **Connect**: Click "Connect" and enter your username
2. **Send Messages**: Type in the message box and press Enter or click "Send"
3. **Receive Messages**: Messages from other users appear automatically
4. **Disconnect**: Click "Disconnect" to leave the chat
5. **Close**: Close the window (will prompt if connected)

## Architecture

```
┌─────────────────┐
│  Chat Server    │
│  (Port 9998)    │
└────────┬────────┘
         │
    ┌────┴────┬────────────┬─────────────┐
    │         │            │             │
┌───▼───┐ ┌──▼────┐ ┌─────▼──┐ ┌───────▼──┐
│Client1│ │Client2│ │Client3 │ │Client N  │
│ (GUI) │ │ (GUI) │ │ (GUI)  │ │  (GUI)   │
└───────┘ └───────┘ └────────┘ └──────────┘
```

## Message Flow

1. **Client Connects**:

   - Client sends username to server
   - Server broadcasts "X joined the chat"

2. **Client Sends Message**:

   - Client sends message to server
   - Server broadcasts to all other clients
   - Sender sees own message immediately

3. **Client Disconnects**:
   - Server detects disconnection
   - Server broadcasts "X left the chat"

## UI Features

### Color Scheme

- **Header**: Messaging green (#075E54)
- **Background**: Messaging chat background (#ECE5DD)
- **Send Button**: Messaging green (#25D366)
- **Disconnect Button**: Red (#DC143C)

### Message Display

- **Server messages**: Gray, italic
- **Your messages**: Green, bold, prefixed with "You:"
- **Other users**: Black, prefixed with username
- **All messages**: Include timestamp

## Technical Details

- **Protocol**: TCP/IP Socket
- **Port**: 9998 (default)
- **Host**: localhost (default)
- **Encoding**: UTF-8
- **Threading**: Multi-threaded for concurrent connections
- **GUI Framework**: Tkinter

## Testing Multiple Clients

To test with multiple clients on the same machine:

1. Start the server once
2. Run the client script multiple times (each in a new terminal/command prompt)
3. Connect each client with a different username
4. Send messages between clients

Example:

```bash
# Terminal 1
python python_socket/chat_server.py

# Terminal 2
python python_socket/chat_client.py  # Username: Alice

# Terminal 3
python python_socket/chat_client.py  # Username: Bob

# Terminal 4
python python_socket/chat_client.py  # Username: Charlie
```

## Customization

You can modify these parameters in the code:

**Server (`chat_server.py`):**

```python
server = ChatServer(host='localhost', port=9998)
```

**Client (`chat_client.py`):**

```python
client = ChatClient(host='localhost', port=9998)
```

## Error Handling

- Connection errors are displayed in message boxes
- Lost connections are automatically detected
- Server shutdown gracefully closes all client connections
- Client disconnect properly notifies server

## Platform Compatibility

- ✓ Windows
- ✓ macOS (includes specific window focus fixes)
- ✓ Linux

## Limitations

- Local network only (localhost by default)
- No message persistence (messages not saved to disk)
- No file sharing
- No encryption
- No user authentication

## Future Enhancements

- [ ] Message history persistence
- [ ] File sharing
- [ ] Private messaging
- [ ] User authentication
- [ ] Encryption
- [ ] Emojis support
- [ ] Online/offline status
- [ ] Message read receipts
- [ ] Typing indicators

## License

This is a educational project for learning socket programming and GUI development with Python.
