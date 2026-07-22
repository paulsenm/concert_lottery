from flask import Flask, render_template, redirect, request, url_for, flash
from flask_login import LoginManager, UserMixin, login_required, login_user, logout_user, current_user
from datetime import timedelta

from models import User, db

app = Flask(__name__)

app.config['SECRET_KEY'] = 'asdfghjkl;!@#$%^&*' #change in prod obv

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"

app.config['REMEMBER_COOKIE_DURATION'] = timedelta(days=30)
app.config['REMEMBER_COOKIE_NAME'] = 'remember_token'
app.config['REMEMBER_COOKIE_SECURE'] = True
app.config['REMEMBER_COOKIE_HTTPONLY'] = True
app.config['REMEMBER_COOKIE_SAMESITE'] = 'Lax'

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)

login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this content'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if current_user:
        print('current user: ', current_user)
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        print('username: ', username)

        if User.query.filter_by(email=email).first():
            print('Email address is already registered.')
            flash('Email address is already registered.', 'error')
            return redirect(url_for('register'))

        if User.query.filter_by(username=username).first():
            print('Username is already registered.')
            flash('Username is already registered.', 'error')
            return redirect(url_for('register'))
        
        user = User(email=email, username=username)
        user.set_password(password=password)

        db.session.add(user)
        db.session.commit()

        print('user registered. username: ', username, ', email: ', email, ', password: ', password)
        flash('Successfully registered.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember', False)

        user = User.query.filter_by(email=email).first()

        if user is None or not user.check_password(password):
            print('bad username: ', email, 'or password: ', password)
            flash('Invalid email or password.', 'error')
            return redirect(url_for('login'))
        
        if not user.is_active:
            flash('User not active.', 'error')
            return redirect(url_for('login'))
        
        login_user(user, remember=remember)
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect(url_for('dashboard'))
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You've been successfully logged out.")
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html', user=current_user)

with app.app_context():
    db.create_all()



if __name__ == '__main__':
    app.run()

