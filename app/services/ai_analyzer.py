import spacy
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import json

# Load NLP models globally to avoid reloading
try:
    nlp = spacy.load("en_core_web_md")
except:
    try:
        nlp = spacy.load("en_core_web_sm")
    except:
        nlp = spacy.blank("en")

model = SentenceTransformer('all-MiniLM-L6-v2')

def extract_skills(text):
    """
    Extract skills using spaCy NER and rule-based tech terms.
    """
    doc = nlp(text)
    
    # Expanded rule-based lists
    tech_keywords = ['python', 'java', 'c++', 'c#', 'javascript', 'typescript', 'react', 'angular', 'node.js', 
                     'sql', 'nosql', 'mongodb', 'postgresql', 'mysql', 'flask', 'django', 'spring',
                     'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'html', 'css', 'machine learning', 
                     'data science', 'nlp', 'rest api', 'graphql', 'git', 'linux']
    
    skills_found = set()
    text_lower = text.lower()
    for kw in tech_keywords:
        if kw in text_lower:
            skills_found.add(kw)
            
    # Add ORG/PRODUCT entities
    for ent in doc.ents:
        if ent.label_ in ['ORG', 'PRODUCT']:
            # Filter somewhat to avoid junk
            if len(ent.text) > 2:
                skills_found.add(ent.text.lower())
            
    return list(skills_found)

def calculate_ats_score(resume_text, job_desc_text):
    embeddings = model.encode([resume_text, job_desc_text])
    score = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    return round(max(0, score * 100), 2)

def generate_improvement_suggestions(missing_skills, score):
    suggestions = []
    if score < 60:
        suggestions.append("Your resume lacks keywords from the job description. Try to tailor it more tightly.")
    if missing_skills:
        suggestions.append(f"Consider learning or emphasizing these skills: {', '.join(missing_skills[:5])}")
    
    suggestions.append("Ensure your resume format is ATS-friendly and uses clear standard headings.")
    return suggestions

def analyze_resume(resume_text, job_desc_text):
    score = calculate_ats_score(resume_text, job_desc_text)
    
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_desc_text)
    
    missing_skills = list(set(jd_skills) - set(resume_skills))
    
    if not jd_skills:
        match_percentage = 100.0
    else:
        match_percentage = round(((len(jd_skills) - len(missing_skills)) / len(jd_skills)) * 100, 2)
        
    suggestions = generate_improvement_suggestions(missing_skills, score)
    
    return {
        'ats_score': score,
        'skills_extracted': json.dumps(resume_skills),
        'missing_skills': json.dumps(missing_skills),
        'match_percentage': match_percentage,
        'improvement_suggestions': json.dumps(suggestions)
    }
