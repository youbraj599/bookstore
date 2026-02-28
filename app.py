from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from models.models import db, User, Book

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///instance/bookstore.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your_secret_key'

db.init_app(app)

# Home route
@app.route('/')
def home():
    books = Book.query.all()
    return render_template('home.html', books=books)

# Books page
@app.route('/books')
def books():
    books = Book.query.all()
    return render_template('books.html', books=books)

# Book details
@app.route('/book/<int:id>')
def book_detail(id):
    book = Book.query.get_or_404(id)
    return render_template('book_detail.html', book=book)

# User registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        hashed_pw = generate_password_hash(request.form['password'], method='sha256')
        new_user = User(username=request.form['username'],
                        email=request.form['email'],
                        password=hashed_pw,
                        role='user')
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please login.')
        return redirect(url_for('login'))
    return render_template('register.html')

# User login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['role'] = user.role
            flash('Logged in successfully!')
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials')
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully')
    return redirect(url_for('home'))

# Profile
@app.route('/profile')
def profile():
    if not session.get('user_id'):
        flash('Please login first')
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)

# Admin dashboard
@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin':
        flash('Access denied')
        return redirect(url_for('login'))
    books = Book.query.all()
    return render_template('admin_dashboard.html', books=books)

# Add book
@app.route('/admin/add', methods=['GET','POST'])
def add_book():
    if session.get('role') != 'admin':
        flash('Access denied')
        return redirect(url_for('login'))
    if request.method == 'POST':
        book = Book(
            title=request.form['title'],
            author=request.form['author'],
            price=float(request.form['price']),
            description=request.form['description'],
            image=request.form['image']
        )
        db.session.add(book)
        db.session.commit()
        flash('Book added successfully!')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_book.html')

# Search
@app.route('/search', methods=['GET'])
def search():
    query = request.args.get('query')
    results = Book.query.filter(Book.title.ilike(f'%{query}%')).all()
    return render_template('books.html', books=results, query=query)

# Contact page
@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)