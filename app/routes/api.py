from flask import Blueprint, jsonify, request, current_app
from app.utils.decorators import token_required
from app.models.resume import JobDescription, Resume
from app.extensions import db
from app.services.extractor import extract_text_from_file
from app.services.ai_analyzer import analyze_resume
import os
import json
from werkzeug.utils import secure_filename

api_bp = Blueprint('api', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_bp.route('/upload', methods=['POST'])
@token_required
def upload_resume(current_user):
    if 'resume' not in request.files:
        return jsonify({'message': 'No file part'}), 400
        
    file = request.files['resume']
    job_desc_text = request.form.get('job_description', '')
    job_title = request.form.get('job_title', 'General position')

    if file.filename == '':
        return jsonify({'message': 'No selected file'}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        upload_folder = current_app.config['UPLOAD_FOLDER']
        
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        resume_text = extract_text_from_file(file_path)
        
        job_id = None
        if job_desc_text.strip():
            new_jd = JobDescription(title=job_title, description_text=job_desc_text, user_id=current_user.id)
            db.session.add(new_jd)
            db.session.flush()
            job_id = new_jd.id
            
        analysis_results = {'ats_score': 0, 'skills_extracted': '[]', 'missing_skills': '[]', 'match_percentage': 0, 'improvement_suggestions': '[]'}
        if job_desc_text.strip():
            analysis_results = analyze_resume(resume_text, job_desc_text)
            
        new_resume = Resume(
            filename=filename,
            file_path=file_path,
            user_id=current_user.id,
            job_id=job_id,
            extracted_text=resume_text,
            ats_score=analysis_results.get('ats_score'),
            skills_extracted=analysis_results.get('skills_extracted'),
            missing_skills=analysis_results.get('missing_skills'),
            match_percentage=analysis_results.get('match_percentage'),
            improvement_suggestions=analysis_results.get('improvement_suggestions')
        )
        db.session.add(new_resume)
        db.session.commit()
        
        return jsonify({
            'message': 'Resume processed successfully',
            'resume_id': new_resume.id,
            'results': analysis_results
        }), 200
        
    return jsonify({'message': 'Allowed file types are pdf, docx'}), 400

@api_bp.route('/history', methods=['GET'])
@token_required
def get_history(current_user):
    resumes = Resume.query.filter_by(user_id=current_user.id).order_by(Resume.uploaded_at.desc()).all()
    results = []
    for r in resumes:
        job_title = r.job_description.title if r.job_description else 'N/A'
        results.append({
            'id': r.id,
            'filename': r.filename,
            'upload_date': r.uploaded_at.strftime('%Y-%m-%d %H:%M'),
            'ats_score': r.ats_score,
            'job_title': job_title
        })
    return jsonify(results), 200

@api_bp.route('/job-descriptions', methods=['GET'])
@token_required
def get_job_descriptions(current_user):
    # Fetch all job descriptions associated with the user
    jds = JobDescription.query.filter_by(user_id=current_user.id).order_by(JobDescription.created_at.desc()).all()
    
    # We want to return unique ones based on title and content, or just all of them.
    # We can group them by title for easier frontend display.
    unique_jds = {}
    for jd in jds:
        if jd.title not in unique_jds:
            unique_jds[jd.title] = jd.description_text
            
    # Convert dict to a list for JSON serialization
    results = [{"title": title, "description": desc} for title, desc in unique_jds.items()]
    
    return jsonify(results), 200
@api_bp.route('/results/<int:resume_id>', methods=['GET'])
@token_required
def get_results(current_user, resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=current_user.id).first()
    if not resume:
        return jsonify({'message': 'Resume not found'}), 404
        
    return jsonify({
        'id': resume.id,
        'filename': resume.filename,
        'ats_score': resume.ats_score,
        'skills_extracted': json.loads(resume.skills_extracted) if resume.skills_extracted else [],
        'missing_skills': json.loads(resume.missing_skills) if resume.missing_skills else [],
        'match_percentage': resume.match_percentage,
        'improvement_suggestions': json.loads(resume.improvement_suggestions) if resume.improvement_suggestions else []
    }), 200
