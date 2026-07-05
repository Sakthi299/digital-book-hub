"""Digital Book Hub - Flask Application with Blueprint Architecture."""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import config


# Initialize extensions
db = SQLAlchemy()


def create_app(config_name='default'):
    """Application factory pattern."""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions with app
    db.init_app(app)

    # Register blueprints
    from blueprints.main import main as main_blueprint
    app.register_blueprint(main_blueprint)

    from blueprints.books import books as books_blueprint
    app.register_blueprint(books_blueprint, url_prefix='/books')

    from blueprints.users import users as users_blueprint
    app.register_blueprint(users_blueprint, url_prefix='/users')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
