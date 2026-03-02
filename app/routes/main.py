from flask import Blueprint, render_template

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/dashboard')
def dashboard():
    return render_template('dashboard/index.html')

@main_bp.route('/results/<int:resume_id>')
def results(resume_id):
    return render_template('dashboard/results.html', resume_id=resume_id)
