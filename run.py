from app import create_app
from app.models.user import User
from app.models.resume import JobDescription, Resume
from app.extensions import db
import os

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'JobDescription': JobDescription, 'Resume': Resume}

if __name__ == '__main__':
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    with app.app_context():
        db.create_all()
        
    app.run(debug=True, port=5000)
