from flask import Flask, render_template_string, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime
import os
from werkzeug.security import generate_password_hash, check_password_hash

# --- CONFIGURATION ---
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or os.urandom(32).hex()
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///project_manager.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# --- DATABASE MODELS ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)  # stores a hash, not the real password
    tasks = db.relationship('Task', backref='author', lazy=True)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    priority = db.Column(db.String(20), nullable=False, default='Medium')
    deadline = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Pending')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

with app.app_context():
    db.create_all()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- UI TEMPLATES (Separated for Stability) ---

# 1. THE LOGIN / REGISTER SCREEN
AUTH_UI = """
<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <title>ProjectFlow | Access</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: { extend: { colors: { primary: '#3b82f6', darkbg: '#0f172a', cardbg: '#1e293b' } } }
        }
    </script>
</head>
<body class="bg-darkbg text-gray-200 font-sans min-h-screen flex flex-col justify-center items-center">
    
    {% with messages = get_flashed_messages() %}
        {% if messages %}
            {% for msg in messages %}
            <div class="absolute top-5 bg-blue-600 text-white px-6 py-3 rounded-lg shadow-lg">{{ msg }}</div>
            {% endfor %}
        {% endif %}
    {% endwith %}

    <div class="bg-cardbg p-8 rounded-2xl shadow-2xl w-96 border border-gray-700">
        <h1 class="text-3xl font-bold mb-2 text-center text-primary">ProjectFlow</h1>
        <p class="text-center text-gray-400 mb-6 text-sm">Student Task Management System</p>
        
        <h2 class="text-xl font-semibold mb-4 text-white border-b border-gray-600 pb-2">{{ title }}</h2>
        
        <form method="POST" class="space-y-4">
            <div>
                <label class="block text-gray-400 text-sm mb-1">Username</label>
                <input type="text" name="username" class="w-full bg-darkbg border border-gray-600 rounded p-3 focus:border-primary focus:outline-none transition text-white" required>
            </div>
            <div>
                <label class="block text-gray-400 text-sm mb-1">Password</label>
                <input type="password" name="password" class="w-full bg-darkbg border border-gray-600 rounded p-3 focus:border-primary focus:outline-none transition text-white" required>
            </div>
            <button class="w-full bg-primary hover:bg-blue-600 text-white font-bold py-3 rounded-lg shadow-lg transform transition hover:scale-105">
                {{ btn_text }}
            </button>
        </form>
        
        <div class="mt-6 text-center text-sm">
            <a href="{{ link_url }}" class="text-gray-400 hover:text-white underline">{{ link_text }}</a>
        </div>
    </div>
</body>
</html>
"""

# 2. THE MAIN DASHBOARD SCREEN
DASHBOARD_UI = """
<!DOCTYPE html>
<html lang="en" class="dark">
<head>
    <meta charset="UTF-8">
    <title>ProjectFlow | Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: { extend: { colors: { primary: '#3b82f6', darkbg: '#0f172a', cardbg: '#1e293b' } } }
        }
    </script>
</head>
<body class="bg-darkbg text-gray-200 font-sans min-h-screen flex flex-col">

    <nav class="bg-cardbg border-b border-gray-700 px-6 py-4 flex justify-between items-center shadow-lg sticky top-0 z-50">
        <div class="flex items-center gap-3">
            <i class="fa-solid fa-rocket text-primary text-2xl"></i>
            <h1 class="text-xl font-bold tracking-wide">ProjectFlow</h1>
        </div>
        <div class="flex items-center gap-4">
            <span class="text-sm text-gray-400 hidden md:inline">User: {{ current_user.username }}</span>
            <a href="{{ url_for('logout') }}" class="bg-red-500 hover:bg-red-600 px-4 py-2 rounded-lg text-sm transition font-bold"><i class="fa-solid fa-sign-out-alt mr-2"></i>Logout</a>
        </div>
    </nav>

    <main class="flex-grow container mx-auto px-4 py-8">
        
        <div class="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div class="bg-cardbg p-6 rounded-xl border-l-4 border-primary shadow-lg">
                <h3 class="text-gray-400 text-xs uppercase tracking-wider">Total Tasks</h3>
                <p class="text-3xl font-bold text-white mt-1">{{ tasks|length }}</p>
            </div>
            <div class="bg-cardbg p-6 rounded-xl border-l-4 border-yellow-500 shadow-lg">
                <h3 class="text-gray-400 text-xs uppercase tracking-wider">Pending</h3>
                <p class="text-3xl font-bold text-white mt-1">{{ tasks|selectattr('status', 'equalto', 'Pending')|list|length }}</p>
            </div>
            <div class="bg-cardbg p-6 rounded-xl border-l-4 border-green-500 shadow-lg">
                <h3 class="text-gray-400 text-xs uppercase tracking-wider">Completed</h3>
                <p class="text-3xl font-bold text-white mt-1">{{ tasks|selectattr('status', 'equalto', 'Done')|list|length }}</p>
            </div>
            
            <div class="md:col-span-1 bg-cardbg p-6 rounded-xl border border-gray-700 h-fit row-span-2">
                <h3 class="font-bold text-lg mb-4 border-b border-gray-700 pb-2 text-white"><i class="fa-solid fa-plus-circle mr-2 text-primary"></i>New Task</h3>
                <form action="{{ url_for('add_task') }}" method="POST" class="space-y-3">
                    <input type="text" name="title" placeholder="Task Title..." class="w-full bg-darkbg border border-gray-600 rounded p-2 text-sm focus:border-primary focus:outline-none text-white" required>
                    <textarea name="description" placeholder="Description..." class="w-full bg-darkbg border border-gray-600 rounded p-2 text-sm focus:border-primary focus:outline-none text-white" rows="3"></textarea>
                    
                    <label class="block text-xs text-gray-400 uppercase">Priority & Deadline</label>
                    <div class="flex gap-2">
                        <select name="priority" class="bg-darkbg border border-gray-600 rounded p-2 text-sm w-1/2 text-white">
                            <option value="Low">Low</option>
                            <option value="Medium" selected>Medium</option>
                            <option value="High">High</option>
                        </select>
                        <input type="date" name="deadline" class="bg-darkbg border border-gray-600 rounded p-2 text-sm w-1/2 text-gray-400 focus:text-white">
                    </div>
                    <button class="w-full bg-primary hover:bg-blue-600 text-white py-2 rounded text-sm font-bold transition shadow-lg mt-2">Add Task</button>
                </form>
            </div>

            <div class="md:col-span-3 space-y-4">
                <h3 class="text-xl font-bold mb-2 text-white">My Backlog</h3>
                {% if not tasks %}
                    <div class="text-center py-10 text-gray-500 bg-cardbg rounded-xl border border-dashed border-gray-700">
                        <p>No active tasks found.</p>
                        <p class="text-sm">Use the form to create your first project task!</p>
                    </div>
                {% endif %}

                {% for task in tasks %}
                <div class="bg-cardbg p-5 rounded-xl border border-gray-700 flex flex-col sm:flex-row justify-between items-start sm:items-center shadow hover:border-gray-500 transition group relative overflow-hidden">
                    <div class="absolute left-0 top-0 bottom-0 w-1 
                        {% if task.priority == 'High' %} bg-red-500
                        {% elif task.priority == 'Medium' %} bg-yellow-500
                        {% else %} bg-gray-500 {% endif %}">
                    </div>

                    <div class="flex-1 ml-3">
                        <div class="flex items-center gap-3 mb-1">
                            <span class="px-2 py-0.5 rounded text-[10px] uppercase font-bold tracking-wider
                                {% if task.priority == 'High' %} bg-red-900 text-red-200
                                {% elif task.priority == 'Medium' %} bg-yellow-900 text-yellow-200
                                {% else %} bg-gray-700 text-gray-300 {% endif %}">
                                {{ task.priority }}
                            </span>
                            <h4 class="font-bold text-lg {{ 'line-through text-gray-500' if task.status == 'Done' else 'text-white' }}">{{ task.title }}</h4>
                        </div>
                        <p class="text-gray-400 text-sm mb-2">{{ task.description }}</p>
                        <div class="text-xs text-gray-500 flex gap-4">
                            <span><i class="fa-regular fa-calendar mr-1"></i> Due: {{ task.deadline or 'No Date' }}</span>
                            <span class="{{ 'text-green-400' if task.status == 'Done' else 'text-yellow-400' }}"><i class="fa-solid fa-circle-notch mr-1"></i> {{ task.status }}</span>
                        </div>
                    </div>
                    
                    <div class="flex gap-2 mt-4 sm:mt-0 opacity-100 sm:opacity-0 sm:group-hover:opacity-100 transition">
                        {% if task.status != 'Done' %}
                        <form method="POST" action="{{ url_for('complete_task', id=task.id) }}" class="inline"><button type="submit" class="p-2 bg-blue-600 hover:bg-blue-500 rounded-lg text-white shadow-lg" title="Mark Done"><i class="fa-solid fa-check"></i></button></form>
                        {% endif %}
                        <form method="POST" action="{{ url_for('delete_task', id=task.id) }}" class="inline"><button type="submit" class="p-2 bg-red-600 hover:bg-red-500 rounded-lg text-white shadow-lg" title="Delete"><i class="fa-solid fa-trash"></i></button></form>
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
    </main>
</body>
</html>
"""

# --- ROUTES ---

@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid Username or Password')
    
    # We now render the AUTH_UI directly. No more confusing replacements.
    return render_template_string(AUTH_UI, title="Member Login", btn_text="Login to Dashboard", link_text="New Student? Register here", link_url="/register")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form['username']).first():
            flash('Username already exists')
        else:
            new_user = User(username=request.form['username'], password=generate_password_hash(request.form['password']))
            db.session.add(new_user)
            db.session.commit()
            flash('Account created successfully. Please login.')
            return redirect(url_for('login'))
            
    return render_template_string(AUTH_UI, title="Create Account", btn_text="Sign Up", link_text="Already have an account? Login", link_url="/login")

@app.route('/dashboard')
@login_required
def dashboard():
    user_tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.priority.asc()).all()
    # We now render the DASHBOARD_UI directly.
    return render_template_string(DASHBOARD_UI, tasks=user_tasks)

@app.route('/add_task', methods=['POST'])
@login_required
def add_task():
    title = request.form.get('title')
    desc = request.form.get('description')
    priority = request.form.get('priority')
    date_str = request.form.get('deadline')
    
    deadline = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else None
    
    new_task = Task(title=title, description=desc, priority=priority, deadline=deadline, author=current_user)
    db.session.add(new_task)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/complete/<int:id>', methods=['POST'])
@login_required
def complete_task(id):
    task = Task.query.get_or_404(id)
    if task.user_id == current_user.id:
        task.status = 'Done'
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_task(id):
    task = Task.query.get_or_404(id)
    if task.user_id == current_user.id:
        db.session.delete(task)
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)
