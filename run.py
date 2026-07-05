"""Entry point for the Digital Book Hub application."""

from digital_book_hub import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
