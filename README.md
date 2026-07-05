# Digital Book Hub

A Flask application with Blueprint architecture for managing a digital book library.

## Directory Structure

```
digital-book-hub/
├── digital_book_hub/
│   ├── __init__.py          # Application factory and extensions
│   ├── config.py            # Configuration classes
│   ├── models/
│   │   ├── __init__.py      # Model imports
│   │   ├── book.py          # Book model
│   │   ├── user.py          # User model
│   │   ├── author.py        # Author model
│   │   └── category.py      # Category model
│   ├── blueprints/
│   │   ├── __init__.py      # Blueprint imports
│   │   ├── main.py          # Main routes (home, about, contact)
│   │   ├── books.py         # Book CRUD operations
│   │   └── users.py         # User CRUD operations
│   ├── static/
│   │   └── uploads/
│   │       ├── pdfs/        # PDF file uploads
│   │       └── covers/      # Book cover image uploads
│   └── templates/
│       ├── base.html        # Base template
│       ├── index.html       # Home page
│       ├── about.html       # About page
│       ├── books/           # Book templates
│       └── users/           # User templates
├── tests/                   # Test files
├── run.py                   # Entry point
├── requirements.txt         # Dependencies
└── .gitignore
```

## Installation

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file with database configuration:
   ```env
   DATABASE_URL=postgresql://username:password@localhost/digital_book_hub
   SECRET_KEY=your-secret-key
   ```

5. Create the database:
   ```bash
   psql -U postgres
   CREATE DATABASE digital_book_hub;
   ```

6. Run the application:
   ```bash
   python run.py
   ```

## Features

- **Book Management**: Create, read, update, and delete books with PDF and cover uploads
- **User Management**: Administer user accounts
- **File Uploads**: Secure file uploads for PDFs and images
- **Blueprint Architecture**: Clean separation of concerns
