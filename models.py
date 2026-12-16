from flask_login import UserMixin
from database import db

class Expense(db.Model):
    
    id = db.Column(db.Integer, primary_key =True)
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    title = db.Column(db.String(100), nullable=False)
    
    amount = db.Column(db.Float, nullable=False)
    
    category = db.Column(db.String(50), nullable=False)
    
    date = db.Column(db.Date, nullable=False)
    
    description = db.Column(db.String(200))
    
    is_deleted = db.Column(db.Boolean, default=False, nullable=False)
    
class User(db.Model, UserMixin):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    role = db.Column(db.String(20), default='user') 
    
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    
class ExpenseDeletionRequest(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    expense_id = db.Column(
        db.Integer,
        db.ForeignKey('expense.id'),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    reason = db.Column(db.String(300), nullable=False)

    status = db.Column(
        db.String(20),
        default='Pending',
        nullable=False
    )

    admin_remark = db.Column(db.String(300))

    created_at = db.Column(
        db.DateTime,
        default=db.func.current_timestamp()
    )

    updated_at = db.Column(
        db.DateTime,
        onupdate=db.func.current_timestamp()
    )
    
    expense_title = db.Column(db.String(100), nullable=False)
    
    expense_amount = db.Column(db.Float, nullable=False)

    