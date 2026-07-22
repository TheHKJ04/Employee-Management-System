from flask import Blueprint, request, redirect, url_for, render_template, session, flash, current_app

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if email == current_app.config.get('ADMIN_EMAIL') and password == current_app.config.get('ADMIN_PASSWORD'):
            session['user_id'] = 'admin'
            session['user_name'] = 'Administrator'
            session['is_admin'] = True
            flash('Admin login successful', 'success')
            return redirect(url_for('home.home'))

        flash('Invalid admin credentials', 'danger')

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/signup')
def signup():
    flash('Admin sign-up is disabled. Please use the admin login form.', 'info')
    return redirect(url_for('auth.login'))
