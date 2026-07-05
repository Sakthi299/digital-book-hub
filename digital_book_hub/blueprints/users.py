"""Users blueprint for Digital Book Hub."""

from flask import Blueprint, request, render_template, flash, redirect, url_for, jsonify
from digital_book_hub.models.user import User
from digital_book_hub import db
from werkzeug.security import generate_password_hash

users = Blueprint('users', __name__, url_prefix='/users')


@users.route('/')
def list_users():
    """List all users."""
    page = request.args.get('page', 1, type=int)
    users_list = User.query.paginate(page=page, per_page=20)
    return render_template('users/list.html', users=users_list)


@users.route('/<int:user_id>')
def view_user(user_id):
    """View a specific user."""
    user = User.query.get_or_404(user_id)
    return render_template('users/detail.html', user=user)


@users.route('/create', methods=['GET', 'POST'])
def create_user():
    """Create a new user."""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        is_admin = request.form.get('is_admin', type=bool)

        # Check if username or email already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'error')
            return redirect(url_for('users.create_user'))

        if User.query.filter_by(email=email).first():
            flash('Email already exists!', 'error')
            return redirect(url_for('users.create_user'))

        user = User(
            username=username,
            email=email,
            is_admin=is_admin or False
        )
        user.set_password(password)
        user.save()

        flash('User created successfully!', 'success')
        return redirect(url_for('users.list_users'))

    return render_template('users/create.html')


@users.route('/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_user(user_id):
    """Edit an existing user."""
    user = User.query.get_or_404(user_id)

    if request.method == 'POST':
        user.username = request.form.get('username')
        user.email = request.form.get('email')
        user.is_admin = request.form.get('is_admin', type=bool)

        # Update password if provided
        password = request.form.get('password')
        if password:
            user.set_password(password)

        user.save()
        flash('User updated successfully!', 'success')
        return redirect(url_for('users.view_user', user_id=user.id))

    return render_template('users/edit.html', user=user)


@users.route('/<int:user_id>/delete', methods=['POST'])
def delete_user(user_id):
    """Delete a user."""
    user = User.query.get_or_404(user_id)
    user.delete()
    flash('User deleted successfully!', 'success')
    return redirect(url_for('users.list_users'))
