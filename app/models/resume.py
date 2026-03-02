from app.extensions import db
from datetime import datetime

class JobDescription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationship
    resumes = db.relationship('Resume', backref='job_description', lazy='dynamic')

class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job_description.id'), nullable=True)
    
    # AI Analysis Data
    extracted_text = db.Column(db.Text, nullable=True)
    ats_score = db.Column(db.Float, nullable=True)
    skills_extracted = db.Column(db.Text, nullable=True)  # JSON string
    missing_skills = db.Column(db.Text, nullable=True)    # JSON string
    match_percentage = db.Column(db.Float, nullable=True)
    improvement_suggestions = db.Column(db.Text, nullable=True) # JSON string
