# 🔐 Secure Financial Report Sharing System

<img width="640" height="854" alt="image" src="https://github.com/user-attachments/assets/564a4d06-b00e-49c5-a1ba-e9badced83c5" />

**A secure web-based file exchange system with symmetric encryption (AES, DES, RC4)**

---

## 📖 Table of Contents

1. [Project Overview](#-project-overview)
2. [Quick Start](#-quick-start)
3. [Project Structure](#-project-structure)
4. [Technology Stack](#-technology-stack)
5. [Key Features](#-key-features)
6. [Database Schema](#-database-schema)
7. [Team Workflow](#-team-workflow-git--flask-migrate)
8. [Development Guide](#-development-guide)
9. [Security Features](#-security-features)
10. [Testing](#-testing)
11. [Implementation Checklist](#-implementation-checklist)

---

## 🎯 Project Overview

A web-based Secure File Exchange System that allows users to upload, store, and share encrypted financial reports. The system uses **symmetric encryption** (AES, DES, RC4) to protect uploaded files and implements controlled data sharing with database-based access control.

### Key Features

✅ **User Management** - Secure registration/login with PBKDF2-SHA256  
✅ **File Encryption** - AES-256, DES, and RC4 with CBC mode  
✅ **File Upload/Download** - Encrypted storage with session key management  
✅ **File Sharing** - Share encrypted files with other users (coming soon)  
✅ **Excel Processing** - Extract and encrypt financial data from .xlsx files  
✅ **Performance Logging** - Track encryption/decryption times for comparison  
✅ **Access Control** - Database-based permissions and authentication  

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- MySQL (via XAMPP recommended)
- Git

### 1. Clone Repository
```bash
git clone https://github.com/NETICS-Laboratory/secure-financial-report-sharing-fantastic-4.git
cd secure-financial-report-sharing-fantastic-4
```

### 2. Setup Environment
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows CMD)
venv\Scripts\activate.bat

# Activate (Windows PowerShell)
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Database
```bash
# Copy environment template
copy .env.example .env

# Edit .env with your settings:
# SECRET_KEY=your-random-secret-key-here
# DATABASE_URL=mysql+pymysql://root:@localhost:3306/kamin_secure_financial_report
```

**Create MySQL database:**
- Open XAMPP Control Panel → Start MySQL
- Open phpMyAdmin: http://localhost/phpmyadmin
- Create database: `kamin_secure_financial_report`

### 4. Initialize Database
```bash
# Run migrations (creates all tables)
flask db upgrade
```

### 5. Run Application
```bash
python app.py
```

**Access at:** http://localhost:5000

### 6. Test It!
1. Click "Register" → Create an account
2. Login with your credentials
3. Upload a file with AES/DES/RC4 encryption
4. Download and verify the file decrypts correctly

---

##  Project Structure

```
secure-financial-report-sharing-fantastic-4/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (DON'T COMMIT!)
├── .env.example                # Environment template
├── extensions.py               # Flask extensions initialization
├── migrations/                 # Database migrations (Flask-Migrate)
│   └── versions/              # Migration files
├── models/                     # Database models (SQLAlchemy)
│   ├── __init__.py
│   ├── user.py                # User model
│   ├── file.py                # File metadata model
│   ├── report.py              # Financial report model
│   ├── share.py               # File sharing model
│   └── log.py                 # Crypto operations log model
├── encryption/                 # Encryption handlers
│   ├── __init__.py
│   ├── aes_handler.py         # AES-256-CBC encryption
│   ├── des_handler.py         # DES-CBC encryption
│   └── rc4_handler.py         # RC4 stream cipher
├── utils/                      # Utility functions
│   ├── __init__.py
│   ├── key_manager.py         # Session key & file key management
│   ├── file_handler.py        # File operations
│   ├── validators.py          # Input validation
│   └── logger.py              # Crypto operation logging
├── routes/                     # Flask blueprints (routes)
│   ├── __init__.py
│   ├── auth.py                # Authentication routes
│   ├── main.py                # Main routes (home, dashboard)
│   └── files.py               # File upload/download/delete
├── templates/                  # HTML templates (Jinja2)
│   ├── base.html              # Base template with navbar
│   ├── index.html             # Landing page
│   ├── dashboard.html         # User dashboard
│   ├── upload.html            # File upload form
│   ├── files.html             # File listing page
│   └── auth/                  # Authentication templates
│       ├── login.html
│       └── register.html
├── static/                     # Static files
│   ├── css/
│   │   └── style.css
│   └── uploads/               # Encrypted file storage
│       └── .gitkeep
└── logs/                       # Application logs
    └── .gitkeep
```

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| **Backend** | Flask 3.0.0 (Python) |
| **Database** | MySQL 8.x |
| **ORM** | SQLAlchemy 3.1.1 |
| **Migrations** | Flask-Migrate 4.0.5 |
| **Authentication** | Flask-Login 0.6.3 |
| **Password Hashing** | Werkzeug PBKDF2-SHA256 |
| **Encryption (AES)** | `cryptography` 41.0.7 |
| **Encryption (DES/RC4)** | `pycryptodome` 3.19.0 |
| **Excel Processing** | `openpyxl` 3.1.2 |
| **Database Driver** | PyMySQL 1.1.0 |
| **Frontend** | HTML5, CSS3, JavaScript |

---

## ✨ Key Features

### 1. User Authentication
- Secure registration with username/email uniqueness
- Login with "Remember Me" functionality
- Password hashing with PBKDF2-SHA256 (600,000 iterations)
- Session key generation for file key encryption
- Protected routes with `@login_required` decorator

### 2. File Encryption
- **AES-256-CBC**: Military-grade encryption (recommended)
- **DES-CBC**: Classic encryption standard
- **RC4**: Stream cipher for comparison
- Unique encryption key per file
- IV (Initialization Vector) for CBC modes
- File keys encrypted with user's session key

### 3. File Upload & Storage
- Validate file type (.xlsx, .png, .jpg, .pdf, .txt, etc.)
- Validate file size (max 16 MB)
- Generate UUID for unique filenames
- Encrypt file before storage
- Store encrypted filename, IV, algorithm in database
- Log encryption time for performance analysis

### 4. File Download & Decryption
- **Decrypt**: Download original file (automatic decryption)
- **Raw**: Download encrypted file (for verification)
- Access control (only file owner can download)
- Decrypt file key using session key
- Log decryption time

### 5. Excel Processing (.xlsx only)
- Parse Excel files with `openpyxl`
- Extract financial data from specific cells (B2, B3, B4)
- Encrypt each value individually
- Store in `financial_reports` table
- Note: Old .xls format not supported (ZIP format required)

### 6. Crypto Operation Logging
- Log every encryption/decryption operation
- Track algorithm used, file size, execution time
- Success/failure status
- Timestamp for audit trail

---

## 🗄️ Database Schema

### Tables

#### 1. `users`
```sql
id              INTEGER PRIMARY KEY
username        VARCHAR(80) UNIQUE NOT NULL
email           VARCHAR(120) UNIQUE NOT NULL
password_hash   VARCHAR(256) NOT NULL
session_key     VARCHAR(256)           -- Encrypted with master key
created_at      DATETIME NOT NULL
```

#### 2. `files`
```sql
id                  INTEGER PRIMARY KEY
file_uuid           VARCHAR(36) UNIQUE NOT NULL
original_filename   VARCHAR(256) NOT NULL
encrypted_filename  VARCHAR(256) NOT NULL
file_type           VARCHAR(50)
file_size           INTEGER
encrypted_size      INTEGER
owner_id            INTEGER FK → users.id
encryption_algorithm VARCHAR(10) NOT NULL    -- 'AES', 'DES', 'RC4'
cipher_mode         VARCHAR(10)              -- 'CBC', NULL
encrypted_key       VARCHAR(512) NOT NULL    -- File key encrypted with session key
iv                  VARCHAR(256)             -- Hex-encoded IV for CBC
encryption_time     FLOAT
uploaded_at         DATETIME NOT NULL
upload_date         DATETIME NOT NULL
```

#### 3. `financial_reports`
```sql
id              INTEGER PRIMARY KEY
file_id         INTEGER FK → files.id
revenue         TEXT                    -- Encrypted hex
revenue_iv      VARCHAR(256)
expenses        TEXT                    -- Encrypted hex
expenses_iv     VARCHAR(256)
net_profit      TEXT                    -- Encrypted hex
net_profit_iv   VARCHAR(256)
encrypted_key   VARCHAR(512)            -- Report key encrypted with session key
report_date     DATETIME NOT NULL
```

#### 4. `file_shares`
```sql
id                  INTEGER PRIMARY KEY
file_id             INTEGER FK → files.id
owner_id            INTEGER FK → users.id
shared_with_user_id INTEGER FK → users.id
permission          VARCHAR(20)         -- 'view', 'download'
shared_at           DATETIME NOT NULL
```

#### 5. `crypto_logs`
```sql
id              INTEGER PRIMARY KEY
operation       VARCHAR(20) NOT NULL    -- 'encrypt', 'decrypt'
algorithm       VARCHAR(10) NOT NULL    -- 'AES', 'DES', 'RC4'
file_id         INTEGER FK → files.id
user_id         INTEGER FK → users.id
execution_time  FLOAT NOT NULL
data_size       INTEGER NOT NULL
success         BOOLEAN NOT NULL
timestamp       DATETIME NOT NULL
```

---

## 🔄 Team Workflow (Git + Flask-Migrate)

### Daily Workflow

#### Morning (Pull Latest Changes)
```bash
git pull origin main
flask db upgrade    # Apply any new migrations
python app.py       # Start working
```

#### When You Change a Model
```bash
# 1. Edit model (e.g., add new field)
# models/user.py
class User(db.Model):
    phone = db.Column(db.String(20))  # NEW FIELD

# 2. Create migration
flask db migrate -m "Add phone field to users"

# 3. Apply to your database
flask db upgrade

# 4. Test it works
python app.py

# 5. Commit and push
git add models/user.py
git add migrations/versions/xxxx_add_phone.py
git commit -m "Add phone field to User model"
git push origin main
```

#### When Teammate Changes Database
```bash
# 1. Pull their changes
git pull origin main

# 2. Apply their migrations
flask db upgrade

# 3. Continue working
python app.py
```

### What to Commit to Git

**✅ DO Commit:**
- `migrations/` folder and version files
- All `.py` files (models, routes, encryption, utils)
- `templates/`, `static/css/`, `static/js/`
- `requirements.txt`
- `.env.example` (template)
- `.gitignore`
- `README.md`, documentation

**❌ DON'T Commit:**
- `.env` (contains secrets!)
- `venv/` (virtual environment)
- `__pycache__/` (Python cache)
- `static/uploads/` (user files)
- `*.db`, `*.sqlite` (database files)
- `.vscode/`, `.idea/` (IDE settings)

---

## 💻 Development Guide

### Running the Application

```bash
# Activate virtual environment
venv\Scripts\activate.bat

# Run development server
python app.py

# Or use Flask CLI
flask run
```

**Access at:** http://localhost:5000

### Creating a New Model

**Example: Create a Comment model**

```python
# models/comment.py
from extensions import db
from datetime import datetime

class Comment(db.Model):
    __tablename__ = 'comments'
    
    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.Integer, db.ForeignKey('files.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

**Create migration:**
```bash
flask db migrate -m "Add comments table"
flask db upgrade
```

### Creating a New Route

**Example: Add a profile page**

```python
# routes/main.py
from flask import render_template
from flask_login import login_required, current_user

@main_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)
```

### Using Encryption Handlers

```python
from encryption.aes_handler import AESHandler
from utils.key_manager import generate_file_key

# Generate key
key = generate_file_key('AES')  # Returns 32 bytes for AES-256

# Initialize handler
handler = AESHandler(key)

# Encrypt
data = b"Secret message"
ciphertext, iv, encryption_time = handler.encrypt(data)

# Decrypt
plaintext, decryption_time = handler.decrypt(ciphertext, iv)
```

---

## Security Features

### Password Security
- **Algorithm**: PBKDF2-SHA256
- **Iterations**: 600,000 (OWASP recommended)
- **Salt**: Unique per password (auto-generated)
- **Format**: `pbkdf2:sha256:600000$salt$hash`

### File Encryption
- **AES**: 256-bit keys, CBC mode, random IV per file
- **DES**: 64-bit keys, CBC mode, random IV per file
- **RC4**: 128-bit keys, stream cipher (no IV)
- **Key Management**: File keys encrypted with user session keys

### Session Key Management
- Generated on first login (256-bit random)
- Stored base64-encoded in database
- Used to encrypt all file encryption keys
- Never transmitted to client

### Access Control
- Route protection with `@login_required`
- Owner verification before file access
- Foreign key constraints in database
- Prepared statements (SQLAlchemy ORM)

---

## 🧪 Testing

### Manual Testing Checklist

#### Phase 1: Authentication ✅ COMPLETE
- [x] Register new user (unique username/email)
- [x] Login with correct credentials
- [x] Login fails with wrong password
- [x] Logout works
- [x] Password is hashed in database (check phpMyAdmin)
- [x] Session persists across page reloads

#### Phase 2: File Upload ✅ COMPLETE
- [x] Upload .txt file with AES
- [x] Upload .xlsx file with DES
- [x] Upload .png image with RC4
- [x] Upload fails for .exe file (not allowed)
- [x] Upload fails for file > 16 MB
- [x] File encrypted on disk (check static/uploads/)
- [x] Metadata stored in database

#### Phase 3: File Download ✅ COMPLETE
- [x] Download decrypted file matches original
- [x] Download raw shows encrypted gibberish
- [x] Download fails for other user's file
- [x] Large PDF downloads work (not corrupted)
- [x] IDM download manager compatibility

#### Phase 4: Excel Processing ✅ COMPLETE
- [x] .xlsx file processes correctly
- [x] .xls file uploads but skips processing (expected)
- [x] Financial data encrypted in database
- [x] Cell values (B2, B3, B4) extracted

#### Phase 5: Crypto Logging ✅ COMPLETE
- [x] Every operation logged in crypto_logs table
- [x] Encryption times recorded
- [x] Algorithm and file size captured
- [x] Success/failure status tracked

#### Phase 6: File Deletion ✅ COMPLETE
- [x] Delete file works correctly
- [x] Cascade deletes crypto_logs first
- [x] Cascade deletes financial_reports
- [x] File removed from disk

---

## 📋 Implementation Checklist

### 📦 Phase 1: Project Setup & Foundation ✅ COMPLETE

**Environment Setup**
- [x] Create virtual environment
- [x] Install requirements
- [x] Create `.env` file
- [x] Generate SECRET_KEY
- [x] Create directory structure
- [x] Test Flask installation

**Database Models**
- [x] Create `models/user.py` - User model
- [x] Create `models/file.py` - File model
- [x] Create `models/report.py` - FinancialReport model
- [x] Create `models/share.py` - FileShare model
- [x] Create `models/log.py` - CryptoLog model
- [x] Set up SQLAlchemy
- [x] Initialize database with Flask-Migrate
- [x] Test database creation

**User Authentication**
- [x] Create `routes/auth.py` - Registration route
- [x] Create `routes/auth.py` - Login route
- [x] Create `routes/auth.py` - Logout route
- [x] Set up Flask-Login user loader
- [x] Implement password hashing (PBKDF2-SHA256)
- [x] Test registration with dummy user
- [x] Test login/logout functionality
- [x] Implement session key generation

**Templates (Basic)**
- [x] Create `templates/base.html` - Base template with navbar
- [x] Create `templates/auth/register.html` - Registration form
- [x] Create `templates/auth/login.html` - Login form
- [x] Create `templates/dashboard.html` - User dashboard
- [x] Add basic CSS styling (`static/css/style.css`)
- [x] Test navigation between pages

---

### 🔐 Phase 2: Encryption Implementation ✅ COMPLETE

**Encryption Handlers**
- [x] Create `encryption/aes_handler.py` - AESHandler class
- [x] Implement AES encrypt method (with IV generation)
- [x] Implement AES decrypt method
- [x] Test AES encryption/decryption independently
- [x] Create `encryption/des_handler.py` - DESHandler class
- [x] Implement DES encrypt method
- [x] Implement DES decrypt method
- [x] Test DES encryption/decryption independently
- [x] Create `encryption/rc4_handler.py` - RC4Handler class
- [x] Implement RC4 encrypt method
- [x] Implement RC4 decrypt method
- [x] Test RC4 encryption/decryption independently

**Key Management**
- [x] Create `utils/key_manager.py`
- [x] Implement session key generation function
- [x] Implement file key generation
- [x] Implement key encryption/decryption with session key
- [x] Test key generation with different inputs

**Utility Functions**
- [x] Create `utils/logger.py` - Crypto operation logging
- [x] Create `utils/file_handler.py` - File operations
- [x] Create `utils/validators.py` - Input validation
- [x] Implement allowed file extension check
- [x] Implement file size validation
- [x] Test utility functions

---

### 📁 Phase 3: File Upload & Storage ✅ COMPLETE

**File Upload Route**
- [x] Create `routes/files.py` - Upload route
- [x] Implement file upload form
- [x] Add algorithm selection (AES/DES/RC4)
- [x] Validate uploaded file
- [x] Generate UUID for file
- [x] Read file data (binary)
- [x] Create `templates/upload.html` - Upload form

**File Encryption & Storage**
- [x] Encrypt uploaded file with selected algorithm
- [x] Generate and store IV (for CBC mode)
- [x] Save encrypted file to disk (`static/uploads/`)
- [x] Store file metadata in database
- [x] Encrypt file key with user's session key
- [x] Record encryption time
- [x] Log crypto operation
- [x] Display success message to user

**File Download & Decryption**
- [x] Create download route (decrypt mode)
- [x] Create download route (raw encrypted mode)
- [x] Authenticate user
- [x] Authorize user (owner check)
- [x] Decrypt file key using session key
- [x] Decrypt file data
- [x] Log decryption operation
- [x] Return file with proper headers (IDM compatible)

**File Deletion**
- [x] Create delete route
- [x] Delete crypto_logs first (cascade)
- [x] Delete financial_reports (cascade)
- [x] Delete file record
- [x] Delete encrypted file from disk
- [x] Return success message

**Excel Processing**
- [x] Create financial report Excel template
- [x] Implement Excel file parsing (openpyxl)
- [x] Extract values from cells (B2, B3, B4)
- [x] Encrypt each extracted value individually
- [x] Store encrypted values in `financial_reports` table
- [x] Link report to file record
- [x] Test with sample .xlsx file
- [x] Handle .xls files gracefully (not supported)

**Templates & UI**
- [x] Create `templates/files.html` - File listing page
- [x] Display files in table format
- [x] Add Decrypt button (download original)
- [x] Add Raw button (download encrypted)
- [x] Add Delete button with confirmation
- [x] Show file metadata (name, size, algorithm, date)
- [x] Add info box explaining buttons

---

### 🤝 Phase 4: File Sharing & Access Control ⏳ IN PROGRESS

**Sharing Mechanism**
- [ ] Create `routes/sharing.py` - Share file route
- [ ] Create form to share file (enter username)
- [ ] Validate recipient username exists
- [ ] Create share record in database
- [ ] Prevent duplicate shares
- [ ] Display success message
- [ ] Create `templates/share.html` - Share form

**Shared Files View**
- [ ] Create route to view shared files
- [ ] Query files shared with current user
- [ ] Display list of shared files
- [ ] Show who shared each file
- [ ] Add "Download" button for each
- [ ] Create `templates/shared.html`

**Access Control**
- [ ] Implement `user_can_access_file()` function
- [ ] Check if user is owner OR file is shared
- [ ] Update download route with access check
- [ ] Return 403 Forbidden if unauthorized
- [ ] Test access control thoroughly

**Testing Phase 4**
- [ ] User A uploads file
- [ ] User A shares file with User B
- [ ] User B can see file in "Shared with Me"
- [ ] User B can download shared file
- [ ] User C cannot access User A's file
- [ ] User A can see "My Files" and "Shared with Me" separately

---

### 📊 Phase 5: Performance Comparison Dashboard ⏳ TODO

**Data Collection** ✅ COMPLETE
- [x] Verify crypto logs are being created
- [x] Check encryption times are recorded
- [x] Check decryption times are recorded
- [x] Check file sizes are recorded
- [x] Test with various file sizes

**Performance Dashboard** 🔜 PENDING
- [ ] Create `routes/performance.py`
- [ ] Query crypto logs for statistics
- [ ] Calculate averages by algorithm
- [ ] Group by file type/size
- [ ] Create `templates/performance.html`

**Data Visualization** 🔜 PENDING
- [ ] Create comparison table (HTML)
- [ ] Add Chart.js library
- [ ] Create bar chart for encryption times
- [ ] Create bar chart for decryption times
- [ ] Create chart for ciphertext sizes
- [ ] Add filters (by file type, date range)

**Testing Phase 5**
- [ ] View performance dashboard
- [ ] Verify statistics are accurate
- [ ] Compare AES vs DES vs RC4
- [ ] Generate charts successfully
- [ ] Export performance report (optional)

---

### 🎨 Phase 6: UI/UX Polish ⏳ PARTIAL

**Dashboard Improvements** ✅ COMPLETE
- [x] Add file list table (sortable)
- [x] Show file encryption algorithm
- [x] Show upload date
- [x] Show file size
- [ ] Add search/filter functionality
- [ ] Display user statistics (total files, shares)

**Styling** ✅ MOSTLY COMPLETE
- [x] Improve CSS design
- [x] Style forms nicely
- [x] Add icons for buttons
- [x] Improve color scheme
- [ ] Add responsive layout (mobile-friendly)
- [ ] Add loading indicators

**User Experience** ✅ MOSTLY COMPLETE
- [x] Implement flash messages (success/error)
- [x] Improve error messages
- [x] Add info tooltips/boxes
- [ ] Add confirmation dialogs (delete file)
- [ ] Add breadcrumbs for navigation
- [ ] Create user guide page

---

### 🔒 Phase 7: Security Hardening ⏳ PARTIAL

**Input Validation** ✅ COMPLETE
- [x] Validate all form inputs
- [x] Sanitize file names (UUID)
- [x] Check file extensions on server-side
- [x] Limit file upload size (16 MB)
- [x] Prevent path traversal attacks
- [x] Validate username format

**CSRF Protection** ⏳ PARTIAL
- [ ] Enable Flask-WTF CSRF protection
- [ ] Add CSRF tokens to all forms
- [ ] Test CSRF protection works

**Security Headers** 🔜 TODO
- [ ] Add security headers (X-Frame-Options, etc.)
- [ ] Set secure cookie flags
- [ ] Implement rate limiting (optional)

**Error Handling** ✅ MOSTLY COMPLETE
- [x] Handle database errors gracefully
- [x] Handle encryption/decryption errors
- [x] Log errors properly
- [x] Don't expose sensitive info in errors
- [ ] Create custom error pages (404, 403, 500)

---

### 📝 Phase 8: Documentation & Testing ⏳ IN PROGRESS

**Code Documentation** ⏳ PARTIAL
- [x] Add docstrings to key functions
- [x] Add comments for complex logic
- [x] Document environment variables
- [x] Document database schema
- [ ] Create API documentation (if needed)

**User Documentation** ✅ COMPLETE
- [x] Write comprehensive README
- [x] Create team setup guide
- [x] Document encryption algorithms used
- [x] Explain key management
- [x] Add troubleshooting section
- [x] Add implementation checklist

**Testing** ✅ MOSTLY COMPLETE
- [x] Manual testing of all features
- [x] Test edge cases (file formats, sizes)
- [x] Test error scenarios
- [ ] Write unit tests for encryption handlers
- [ ] Write integration tests for routes
- [ ] Perform security testing

---

## 🎯 Current Status Summary

**✅ Completed (Phases 1-3):**
- User authentication with session keys
- File upload with AES/DES/RC4 encryption
- File download (decrypted & raw)
- File deletion with proper cascade
- Excel processing (.xlsx)
- Crypto operation logging
- Basic UI with responsive design

**⏳ In Progress (Phase 4):**
- File sharing between users (model exists, routes needed)

**🔜 Pending (Phases 5-8):**
- Performance comparison dashboard
- Advanced UI features (search, filters)
- CSRF protection
- Custom error pages
- Unit/integration tests

---
