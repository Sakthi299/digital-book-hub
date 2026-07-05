"""Main blueprint for Digital Book Hub."""

from flask import Blueprint, render_template

main = Blueprint('main', __name__)


@main.route('/')
@main.route('/home')
def index():
    """Render the home page."""
    return render_template('index.html')


@main.route('/about')
def about():
    """Render the about page."""
    return render_template('about.html')


@main.route('/contact')
def contact():
    """Render the contact page."""
    return render_template('contact.html')
