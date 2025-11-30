from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] =  os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db = SQLAlchemy(app)


# Модель задачи
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Task {self.title}>'


# Главная страница - список задач
@app.route('/')
def index():
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    return render_template('index.html', tasks=tasks)


# Создание новой задачи
@app.route('/add', methods=['GET', 'POST'])
def add_task():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        
        if not title:
            flash('Название задачи обязательно!', 'error')
            return render_template('add_task.html')
        
        task = Task(title=title, description=description)
        db.session.add(task)
        db.session.commit()
        flash('Задача успешно создана!', 'success')
        return redirect(url_for('index'))
    
    return render_template('add_task.html')


# Редактирование задачи
@app.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):
    task = Task.query.get_or_404(task_id)
    
    if request.method == 'POST':
        task.title = request.form.get('title')
        task.description = request.form.get('description')
        task.updated_at = datetime.utcnow()
        
        if not task.title:
            flash('Название задачи обязательно!', 'error')
            return render_template('edit_task.html', task=task)
        
        db.session.commit()
        flash('Задача успешно обновлена!', 'success')
        return redirect(url_for('index'))
    
    return render_template('edit_task.html', task=task)


# Переключение статуса задачи (выполнена/не выполнена)
@app.route('/toggle/<int:task_id>')
def toggle_task(task_id):
    task = Task.query.get_or_404(task_id)
    task.completed = not task.completed
    task.updated_at = datetime.utcnow()
    db.session.commit()
    return redirect(url_for('index'))


# Удаление задачи
@app.route('/delete/<int:task_id>')
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash('Задача удалена!', 'info')
    return redirect(url_for('index'))


# API для получения статистики
@app.route('/api/stats')
def get_stats():
    total_tasks = Task.query.count()
    completed_tasks = Task.query.filter_by(completed=True).count()
    pending_tasks = total_tasks - completed_tasks
    
    return jsonify({
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks
    })


# Health check endpoint
@app.route('/health')
def health():
    try:
        db.session.execute('SELECT 1')
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'database_url': database_url.replace(db_password, '***')  # скрыть пароль в логах
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500


if __name__ == '__main__':
    with app.app_context():
        try:
            db.create_all()
            print(f"✓ Database connected: {database_url.split('@')[1]}")
        except Exception as e:
            print(f"✗ Database connection failed: {e}")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
