from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash
from dotenv import load_dotenv
from datetime import datetime
import os
from flask import Flask, request, render_template, flash, redirect, url_for
from database import db
import models
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

load_dotenv()

app = Flask(__name__)
app.secret_key = 'expense-tracker-secret-key'

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(models.User, int(user_id))

with app.app_context():
    db.create_all()

    admin = models.User.query.filter_by(
        email="admin@example.com"
    ).first()

    if not admin:
        admin = models.User(
            name="Admin",
            email="admin@example.com",
            password=generate_password_hash("Admin@123"),
            role="admin"
        )

        db.session.add(admin)
        db.session.commit()

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        existing_user = models.User.query.filter_by(email=email).first()

        if existing_user:
            flash('Email already registered!')
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password)

        new_user = models.User(
            name=name,
            email=email,
            password=hashed_password,
            role='user'
        )

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = models.User.query.filter_by(email=email).first()

        if user and not user.is_active:
            flash('Your account has been deactivated. Please contact Admin.')
            return render_template('login.html')

        if user and check_password_hash(user.password, password):

            login_user(user)

            flash('Login successful!')
            return redirect(url_for('home'))

        flash('Invalid email or password!')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():

    logout_user()

    flash('You have been logged out successfully!')
    return redirect(url_for('login'))

@app.route('/')
@login_required
def home():
    if current_user.role == 'admin':
        expenses = models.Expense.query.filter_by(
            is_deleted=False
        ).all()
    else:
        expenses = models.Expense.query.filter_by(
            user_id=current_user.id,
            is_deleted=False
        ).all()

    total_expense = sum(expense.amount for expense in expenses)
    total_transactions = len(expenses)
    category_totals = {}

    for expense in expenses:
        if expense.category in category_totals:
            category_totals[expense.category] += expense.amount
        else:
            category_totals[expense.category] = expense.amount

    highest_expense = max(
        (expense.amount for expense in expenses),
        default=0
    )

    return render_template(
        'index.html',
        expenses=expenses,
        total_expense=total_expense,
        total_transactions=total_transactions,
        highest_expense=highest_expense,
        category_totals=category_totals
    )

@app.route('/admin')
@login_required
def admin_dashboard():

    if current_user.role != 'admin':
        flash('Access denied! Admin only.')
        return redirect(url_for('home'))

    users = models.User.query.all()

    total_users = len(users)

    return render_template(
        'admin_dashboard.html',
        users=users,
        total_users=total_users
    )

@app.route('/admin/toggle-user/<int:id>', methods=['POST'])
@login_required
def toggle_user(id):

    if current_user.role != 'admin':
        flash('Access denied! Admin only.')
        return redirect(url_for('home'))

    user = models.User.query.get_or_404(id)

    if user.role == 'admin':
        flash('Admin account cannot be deactivated!')
        return redirect(url_for('admin_dashboard'))

    user.is_active = not user.is_active

    db.session.commit()

    if user.is_active:
        flash('User activated successfully!')
    else:
        flash('User deactivated successfully!')

    return redirect(url_for('admin_dashboard'))

@app.route('/add-expense', methods=['GET', "POST"])
@login_required
def add_expense():
    
    if request.method == 'GET':
        return render_template('add_expense.html')
    else:
        title = request.form['title']
        if not title.strip():
            flash('Expense title is required!')
            return redirect(url_for('add_expense'))
        amount = float(request.form['amount'])
        if amount <= 0:
            flash('Amount must be greater than zero!')
            return redirect(url_for('add_expense'))
        category = request.form['category']
        if category not in ["Food", "Travel", "Shopping", "Bills", "Other"]:
            flash('Please select a valid category!')
            return redirect(url_for('add_expense'))
        expense_date = datetime.strptime(
            request.form['date'], '%Y-%m-%d'
        ).date()
        today = datetime.today().date()

        if expense_date > today:
            flash('Expense date cannot be in the future!')
            return redirect(url_for('add_expense'))
        description = request.form['description']
        
        expense = models.Expense(
            title=title,
            amount=amount,
            category=category,
            date=expense_date,
            description=description,
            user_id=current_user.id
        )
        
        db.session.add(expense)
        db.session.commit()

        flash('Expense added successfully!')
        return redirect(url_for('home'))
    
@app.route('/edit-expense/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_expense(id):

    if current_user.role == 'admin':
        expense = models.Expense.query.get_or_404(id)
    else:
        expense = models.Expense.query.filter_by(
            id=id,
            user_id=current_user.id
        ).first_or_404()

    if request.method == 'GET':
        return render_template('edit_expense.html', expense=expense)
    else:
        expense.title = request.form['title']
        if not expense.title.strip():
            flash('Expense title is required!')
            return redirect(url_for('edit_expense', id=id))
        expense.amount = float(request.form['amount'])
        if expense.amount <= 0:
            flash('Amount must be greater than zero!')
            return redirect(url_for('edit_expense', id=id))
        expense.category = request.form['category']
        if expense.category not in ["Food", "Travel", "Shopping", "Bills", "Other"]:
            flash('Please select a valid category!')
            return redirect(url_for('edit_expense', id=id))
        expense.date = datetime.strptime(
            request.form['date'], '%Y-%m-%d'
        ).date()
        today = datetime.today().date()

        if expense.date > today:
            flash('Expense date cannot be in the future!')
            return redirect(url_for('edit_expense', id=id))

        expense.description = request.form['description']

        db.session.commit()

        flash('Expense updated successfully!')
        return redirect(url_for('home')) 
    
@app.route('/request-deletion/<int:id>', methods=['GET', 'POST'])
@login_required
def request_deletion(id):

    expense = models.Expense.query.filter_by(
        id=id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == 'POST':

        reason = request.form.get('reason', '').strip()

        if not reason:
            flash('Please provide a reason for deletion.')
            return redirect(url_for('request_deletion', id=id))

        existing_request = models.ExpenseDeletionRequest.query.filter_by(
            expense_id=id,
            user_id=current_user.id,
            status='Pending'
        ).first()

        if existing_request:
            flash('A deletion request is already pending for this expense.')
            return redirect(url_for('home'))

        deletion_request = models.ExpenseDeletionRequest(
            expense_id=id,
            user_id=current_user.id,
            expense_title=expense.title,
            expense_amount=expense.amount,
            reason=reason,
            status='Pending'
        )

        db.session.add(deletion_request)
        db.session.commit()

        flash('Your deletion request has been sent to Admin.')
        return redirect(url_for('home'))

    return render_template('request_deletion.html', expense=expense)

@app.route('/my-messages')
@login_required
def my_messages():

    messages = models.ExpenseDeletionRequest.query.filter_by(
        user_id=current_user.id
    ).order_by(
        models.ExpenseDeletionRequest.created_at.desc()
    ).all()

    return render_template(
        'my_messages.html',
        messages=messages
    )
    
@app.route('/admin/deletion-requests')
@login_required
def admin_deletion_requests():

    if current_user.role != 'admin':
        flash('Access denied! Admin only.')
        return redirect(url_for('home'))

    requests = models.ExpenseDeletionRequest.query.order_by(
        models.ExpenseDeletionRequest.created_at.desc()
    ).all()

    return render_template(
        'admin_deletion_requests.html',
        requests=requests
    )
    
@app.route('/admin/handle-deletion/<int:id>', methods=['POST'])
@login_required
def handle_deletion(id):

    if current_user.role != 'admin':
        flash('Access denied! Admin only.')
        return redirect(url_for('home'))

    deletion_request = models.ExpenseDeletionRequest.query.get_or_404(id)

    if deletion_request.status != 'Pending':
        flash('This request has already been processed.')
        return redirect(url_for('admin_deletion_requests'))

    action = request.form.get('action')
    admin_remark = request.form.get('admin_remark', '').strip()

    if action == 'Approve':

        expense = models.Expense.query.get(deletion_request.expense_id)

        if expense:
            expense.is_deleted = True

        deletion_request.status = 'Approved'
        deletion_request.admin_remark = admin_remark or 'Deletion approved.'

    elif action == 'Reject':

        deletion_request.status = 'Rejected'
        deletion_request.admin_remark = admin_remark or 'Deletion rejected.'

    else:
        flash('Invalid action.')
        return redirect(url_for('admin_deletion_requests'))

    db.session.commit()

    flash('Deletion request processed successfully!')
    return redirect(url_for('admin_deletion_requests'))

if __name__ == '__main__':
    app.run(debug=True)