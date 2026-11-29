# Personal Expense Tracker
## Project Description

Personal Expense Tracker is a web application developed using Python and Flask.

It allows users to manage their daily expenses, track spending, and view expense summaries. It also provides an Admin Dashboard to manage registered users and monitor expenses.
## Features

- User Registration and Login
- Secure Password Hashing
- Role-Based Access (Admin and User)
- Add, View, Edit and Delete Expenses
- Category-Wise Expense Summary
- Dashboard with Expense Statistics
- User-Specific Expense Management
- Admin Dashboard
- Activate and Deactivate User Accounts
- Responsive User Interface
## Technologies Used

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- Flask-Login

### Database
- MySQL

### Frontend
- HTML5
- CSS3
- Jinja2

### Tools
- Visual Studio Code
- Git and GitHub
## Installation and Setup

### 1. Clone the Repository

```bash
git clone <your-github-repository-url>
```

### 2. Open the Project Folder

```bash
cd Flask_Expense_Tracker
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

```bash
venv\Scripts\activate
```

### 5. Install Required Packages

```bash
pip install -r requirements.txt
```

### 6. Configure the Database

Create a MySQL database named `expense_tracker_db`.

Create a `.env` file in the project folder and add:

```env
DATABASE_URL=mysql+pymysql://username:password@localhost/expense_tracker_db
```

Replace `username` and `password` with your own MySQL credentials.

### 7. Run the Application

```bash
python app.py
```

Open your browser and visit:

`http://127.0.0.1:5000/`

> **Important:** These are instructions for someone setting up the project on their computer. Do not add your actual database password or `.env` file to GitHub.

## Project Structure

```text
Flask_Expense_Tracker/
│
├── app.py
├── database.py
├── models.py
├── .gitignore
├── requirements.txt
├── README.md
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── add_expense.html
│   ├── edit_expense.html
│   ├── register.html
│   ├── login.html
│   └── admin_dashboard.html
│
└── static/
    └── style.css
```

**Note:** This is a description of your project structure. Do not upload the `venv` folder or `.env` file to GitHub.

## Testing

The application was manually tested for the following features:

- User Registration and Login
- Adding, Editing and Deleting Expenses
- User-Specific Expense Visibility
- Role-Based Access Control
- Admin Dashboard Access
- User Account Activation and Deactivation
- Logout Protection
- Expense Dashboard Calculations




