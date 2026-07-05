"""Books blueprint for Digital Book Hub."""

from flask import Blueprint, request, render_template, flash, redirect, url_for, jsonify, send_from_directory
from digital_book_hub.models import Book, ReadingProgress
from digital_book_hub import db
from werkzeug.utils import secure_filename
from flask import current_app
import os
import mimetypes

books = Blueprint('books', __name__)


def allowed_file(filename):
    """Check if the file extension is allowed."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def ensure_upload_folder(folder):
    """Ensure the upload folder exists."""
    if not os.path.exists(folder):
        os.makedirs(folder)


@books.route('/')
def list_books():
    """List all books."""
    page = request.args.get('page', 1, type=int)
    books_list = Book.query.paginate(page=page, per_page=20)
    return render_template('books/list.html', books=books_list)


@books.route('/<int:book_id>')
def view_book(book_id):
    """View a specific book."""
    book = Book.query.get_or_404(book_id)
    return render_template('books/reader.html', book=book)


@books.route('/upload', methods=['POST'])
def upload_pdf():
    """
    Securely accept PDF file uploads and save to local folder.

    Expects:
    - File input named 'pdf'
    - Optional form data: title, author, description, owner_id

    Returns:
    - JSON response with success status and file path
    """
    # Check if file is present
    if 'pdf' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    pdf_file = request.files['pdf']

    # Check if file has a name
    if pdf_file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    # Validate file type
    if not allowed_file(pdf_file.filename):
        return jsonify({'error': 'Invalid file type. Only PDF files are allowed'}), 400

    # Secure the filename
    filename = secure_filename(pdf_file.filename)
    if not filename.lower().endswith('.pdf'):
        filename += '.pdf'

    # Ensure upload directory exists
    upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'pdfs')
    ensure_upload_folder(upload_folder)

    # Save the file
    file_path = os.path.join(upload_folder, filename)
    pdf_file.save(file_path)

    # Store relative path in database
    relative_path = os.path.join('uploads', 'pdfs', filename)
    full_path = file_path

    return jsonify({
        'success': True,
        'filename': filename,
        'relative_path': relative_path,
        'full_path': full_path
    }), 200


@books.route('/pdf/<int:book_id>/view')
def serve_pdf(book_id):
    """
    Securely serve/stream PDF files to authenticated users.

    This route:
    1. Verifies the user is authenticated
    2. Validates the book exists
    3. Checks the user has access to the book
    4. Streams the PDF file securely

    Args:
        book_id: The ID of the book to serve

    Returns:
        PDF file stream or error response
    """
    from flask import session
    from digital_book_hub.models import User

    # Check if user is authenticated
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Authentication required'}), 401

    # Get the user from database
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    # Get the book
    book = Book.query.get_or_404(book_id)

    # Check user access (owner or admin)
    if book.owner_id != user_id and not user.is_admin:
        return jsonify({'error': 'Access denied'}), 403

    # Get the absolute file path
    if not book.pdf_path:
        return jsonify({'error': 'PDF file not found'}), 404

    # Construct absolute path
    pdf_absolute_path = os.path.join(current_app.config['UPLOAD_FOLDER'], book.pdf_path)

    # Security check: ensure the path is within the upload folder
    upload_folder = os.path.abspath(current_app.config['UPLOAD_FOLDER'])
    requested_path = os.path.abspath(pdf_absolute_path)
    if not requested_path.startswith(os.path.join(upload_folder, 'pdfs') + os.sep):
        return jsonify({'error': 'Invalid file path'}), 400

    # Verify file exists
    if not os.path.exists(pdf_absolute_path):
        return jsonify({'error': 'File not found'}), 404

    # Get file size for Content-Length header
    file_size = os.path.getsize(pdf_absolute_path)

    # Determine MIME type
    mimetype, _ = mimetypes.guess_type(pdf_absolute_path)
    if mimetype is None:
        mimetype = 'application/pdf'

    # Serve the file
    response = send_from_directory(
        directory=os.path.dirname(pdf_absolute_path),
        path=os.path.basename(pdf_absolute_path),
        mimetype=mimetype,
        as_attachment=False  # Set to True if you want download instead of inline viewing
    )
    response.headers['Content-Length'] = file_size
    response.headers['X-Content-Type-Options'] = 'nosniff'

    return response


@books.route('/create', methods=['GET', 'POST'])
def create_book():
    """Create a new book with PDF upload."""
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        isbn = request.form.get('isbn')
        description = request.form.get('description')
        category = request.form.get('category')

        book = Book(
            title=title,
            author=author,
            isbn=isbn,
            description=description,
            category=category
        )

        # Handle PDF upload
        pdf_file = request.files.get('pdf')
        if pdf_file and allowed_file(pdf_file.filename):
            filename = secure_filename(pdf_file.filename)
            if not filename.lower().endswith('.pdf'):
                filename += '.pdf'

            upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'pdfs')
            ensure_upload_folder(upload_folder)

            pdf_path = os.path.join(upload_folder, filename)
            pdf_file.save(pdf_path)
            book.pdf_path = os.path.join('uploads', 'pdfs', filename)

        # Handle cover upload
        cover_file = request.files.get('cover')
        if cover_file and allowed_file(cover_file.filename):
            filename = secure_filename(cover_file.filename)
            cover_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'covers')
            ensure_upload_folder(cover_folder)

            cover_path = os.path.join(cover_folder, filename)
            cover_file.save(cover_path)
            book.cover_path = os.path.join('uploads', 'covers', filename)

        # Set current user as owner if logged in
        from flask import session
        user_id = session.get('user_id')
        if user_id:
            book.owner_id = user_id

        book.save()
        flash('Book created successfully!', 'success')
        return redirect(url_for('books.list_books'))

    return render_template('books/create.html')


@books.route('/<int:book_id>/edit', methods=['GET', 'POST'])
def edit_book(book_id):
    """Edit an existing book."""
    book = Book.query.get_or_404(book_id)

    if request.method == 'POST':
        book.title = request.form.get('title')
        book.author = request.form.get('author')
        book.isbn = request.form.get('isbn')
        book.description = request.form.get('description')
        book.category = request.form.get('category')

        # Handle PDF upload
        pdf_file = request.files.get('pdf')
        if pdf_file and allowed_file(pdf_file.filename):
            filename = secure_filename(pdf_file.filename)
            if not filename.lower().endswith('.pdf'):
                filename += '.pdf'

            upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'pdfs')
            ensure_upload_folder(upload_folder)

            pdf_path = os.path.join(upload_folder, filename)
            pdf_file.save(pdf_path)

            # Delete old file if exists
            if book.pdf_path:
                old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], book.pdf_path)
                if os.path.exists(old_path):
                    os.remove(old_path)

            book.pdf_path = os.path.join('uploads', 'pdfs', filename)

        # Handle cover upload
        cover_file = request.files.get('cover')
        if cover_file and allowed_file(cover_file.filename):
            filename = secure_filename(cover_file.filename)
            cover_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'covers')
            ensure_upload_folder(cover_folder)

            cover_path = os.path.join(cover_folder, filename)
            cover_file.save(cover_path)

            # Delete old file if exists
            if book.cover_path:
                old_path = os.path.join(current_app.config['UPLOAD_FOLDER'], book.cover_path)
                if os.path.exists(old_path):
                    os.remove(old_path)

            book.cover_path = os.path.join('uploads', 'covers', filename)

        book.save()
        flash('Book updated successfully!', 'success')
        return redirect(url_for('books.view_book', book_id=book.id))

    return render_template('books/edit.html', book=book)


@books.route('/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    """Delete a book."""
    book = Book.query.get_or_404(book_id)

    # Delete associated files
    if book.pdf_path:
        pdf_path = os.path.join(current_app.config['UPLOAD_FOLDER'], book.pdf_path)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)

    if book.cover_path:
        cover_path = os.path.join(current_app.config['UPLOAD_FOLDER'], book.cover_path)
        if os.path.exists(cover_path):
            os.remove(cover_path)

    book.delete()
    flash('Book deleted successfully!', 'success')
    return redirect(url_for('books.list_books'))


@books.route('/<int:book_id>/progress', methods=['POST'])
def update_progress(book_id):
    """
    Update reading progress for the current user.

    Expects JSON: {"page_number": 123}
    """
    from flask import session, request

    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Authentication required'}), 401

    book = Book.query.get_or_404(book_id)

    data = request.get_json()
    if not data or 'page_number' not in data:
        return jsonify({'error': 'Page number required'}), 400

    page_number = data['page_number']

    # Create or update reading progress
    progress = ReadingProgress.query.filter_by(user_id=user_id, book_id=book_id).first()
    if not progress:
        progress = ReadingProgress(
            user_id=user_id,
            book_id=book_id,
            page_number=page_number,
            last_page_read=page_number
        )
        db.session.add(progress)
    else:
        progress.update_page(page_number)

    return jsonify({
        'success': True,
        'page_number': page_number,
        'last_read_at': progress.last_read_at.isoformat()
    })
