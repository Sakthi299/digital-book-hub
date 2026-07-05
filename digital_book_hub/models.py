"""SQLAlchemy database models for Digital Library."""

from datetime import datetime
from digital_book_hub import db


class User(db.Model):
    """User database model."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, unique=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    reading_progress = db.relationship('ReadingProgress', back_populates='user', cascade='all, delete-orphan')
    books = db.relationship('Book', back_populates='owner', cascade='all, delete-orphan')

    def set_password(self, password):
        """Hash and set the user's password."""
        from werkzeug.security import generate_password_hash
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Check if the provided password matches the hashed password."""
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Book(db.Model):
    """Book database model for storing digital library information."""
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    author = db.Column(db.String(255), nullable=False)
    isbn = db.Column(db.String(13), unique=True)
    description = db.Column(db.Text)
    publication_date = db.Column(db.Date)
    publisher = db.Column(db.String(255))
    category = db.Column(db.String(100))

    # File paths (relative paths stored, folder defined in config)
    pdf_path = db.Column(db.String(500), nullable=True)
    cover_path = db.Column(db.String(500), nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    owner = db.relationship('User', back_populates='books')

    # Reading progress tracking
    reading_progress = db.relationship('ReadingProgress', back_populates='book', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Book {self.title}>'

    def save(self):
        """Save the book to the database."""
        db.session.add(self)
        db.session.commit()

    def delete(self):
        """Delete the book from the database."""
        db.session.delete(self)
        db.session.commit()


class ReadingProgress(db.Model):
    """Reading progress tracking for books."""
    __tablename__ = 'reading_progress'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    page_number = db.Column(db.Integer, nullable=False, default=1)
    last_page_read = db.Column(db.Integer, nullable=False, default=1)
    total_pages = db.Column(db.Integer, nullable=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_read_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship('User', back_populates='reading_progress')
    book = db.relationship('Book', back_populates='reading_progress')

    __table_args__ = (
        db.UniqueConstraint('user_id', 'book_id', name='uq_user_book_progress'),
    )

    def __repr__(self):
        return f'<ReadingProgress User:{self.user_id} Book:{self.book_id} Page:{self.last_page_read}>'

    def save(self):
        """Save the reading progress to the database."""
        db.session.add(self)
        db.session.commit()

    def update_page(self, page_number):
        """Update the current page number and last read timestamp."""
        self.last_page_read = page_number
        self.last_read_at = datetime.utcnow()
        db.session.commit()
