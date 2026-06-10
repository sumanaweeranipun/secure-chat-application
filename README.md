# Secure Chat Application

A desktop-based secure chat application built with Python Tkinter, featuring encrypted communication, user authentication, and real-time messaging.

## Features
- **Secure Communication**: TLS 1.2+ encryption for all network traffic
- **User Authentication**: Registration and login system with strong password hashing
- **Real-time Messaging**: Instant message delivery between connected clients
- **Persistent Storage**: SQLite database for user credentials and message history
- **User Interface**: Custom Tkinter GUI with light/dark themes
- **Network Awareness**: Real-time updates of online/offline users
- **Message History**: Loads previous conversations on startup

## Team Contributions
- **GUI Development**: Malala Aloka Bandaralage Shirantha Kaushalya Bandara
- **Server-Side Implementation**: Hondamuni Mendis Gihan Lahiru Kavinda
- **Database Design & Implementation**: SAEED Muhammad Waqas
- **Security Testing & Integration**: Nipun Dilantha Sumanaweera

## Technical Details

### Architecture
- **Client**: Python Tkinter GUI with MVC-like structure (ViewModel pattern)
- **Server**: Multi-threaded TCP server with socket.per-client handling
- **Communication**: JSON-based protocol over TCP (port 6000)
- **Security**: TLS encryption (optional but enabled by default)
- **Database**: SQLite with tables for users and messages

### Technologies
- **Language**: Python 3.x
- **GUI Framework**: Tkinter (standard library)
- **Networking**: Raw sockets + SSL/TLS wrapper
- **Database**: SQLite3
- **Security**: PBKDF2-HMAC-SHA256 password hashing, TLS 1.2+

## Project Structure
`
CHATAPP/
├── client/                 # GUI components
│   ├── views/              # Login and chat interfaces
│   ├── viewmodel.py        # Application state management
│   └── client_network.py   # Network communication layer
├── server/                 # Server logic
│   ├── server_main.py      # Server entry point
│   ├── handlers.py         # Request processing
│   └── protocol.py         # Message format definitions
├── common/                 # Shared configuration
│   └── config.py           # Server settings
├── security/               # Security components
│   ├── generate_dev_cert.py # Certificate generation
│   └── security.py         # Password hashing utilities (PBKDF2)
├── data/                   # Data storage
│   ├── chat.db             # SQLite database
│   └── schema.sql          # Database schema
├── run_client.py           # Client entry point
├── run_server.py           # Server entry point
├── signup_page.py          # User registration interface
└── build_exe.ps1           # PowerShell script for building executable
`

## Setup Instructions

1. **Prerequisites**: Python 3.x installed on your system

2. **Generate Development Certificates** (first time only):
   `bash
   python security/generate_dev_cert.py
   `

3. **Start the Server**:
   `bash
   python run_server.py
   `

4. **Start Clients**:
   `bash
   python run_client.py
   `
   - For additional clients, run the command in separate terminals

5. **Usage**:
   - Register new accounts or login with existing credentials
   - Chat in real-time with other connected users
   - Toggle between light/dark themes using the button in chat interface
   - See online users list update in real-time

## Security Features

### Database Security
- **Password Storage**: Industry-standard PBKDF2-HMAC-SHA256 with:
  - Random 16-byte salt per password
  - 100,000 iterations for key stretching
  - Protection against rainbow table and brute-force attacks
- **Backward Compatibility**: Also supports legacy SHA-256 hashes (for existing data migration)
- **Schema**: 
  - users table: username (UNIQUE), password_hash (TEXT), created_at
  - messages table: sender_id, 
eceiver_id (nullable for broadcasts), ody, 	s
  - Foreign key constraints maintain referential integrity

### Transport Security
- **TLS 1.2+ Encryption**: All network traffic encrypted by default
- **Certificate Management**: Self-signed certificates for development (replace with CA-signed for production)
- **Secure Handshake**: Proper SSL/TLS context configuration

### Additional Security Measures
- **Input Validation**: Basic validation on username/password fields
- **Parameterized Queries**: SQL injection prevention through proper query parameterization
- **Error Handling**: Graceful degradation without leaking sensitive information

## Security Notes
- Passwords are never stored in plaintext; only salted hashes are persisted
- All network traffic between clients and server is encrypted using TLS 1.2+
- The application uses PBKDF2 with a high iteration count (100,000) for robust password protection
- For production deployment, replace self-signed certificates with those from a trusted Certificate Authority

## Building Executable
See uild_exe.ps1 for instructions on creating a standalone executable using PyInstaller.

## License
[Specify your license here - e.g., MIT, GPL, etc.]

## Acknowledgments
Special thanks to all team members for their contributions to this secure communication application.
