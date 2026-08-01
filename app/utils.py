import os
import re
import hashlib
import uuid
from pathlib import Path
from werkzeug.utils import secure_filename
from flask import current_app
from docx import Document
import PyPDF2
import spacy
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords

nltk.download('stopwords', quiet=True)
try:
    nlp = spacy.load('en_core_web_sm')
except OSError:
    nlp = spacy.blank('en')

STOP_WORDS = set(stopwords.words('english')) if 'stopwords' in nltk.data.path else set()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, password_hash):
    return hash_password(password) == password_hash


def save_upload(file):
    filename = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_name)
    file.save(path)
    return unique_name, path


def extract_text_from_resume(path):
    ext = Path(path).suffix.lower()
    if ext == '.pdf':
        reader = PyPDF2.PdfReader(path)
        text = "\n".join(page.extract_text() or '' for page in reader.pages)
        return text
    if ext == '.docx':
        doc = Document(path)
        return "\n".join(paragraph.text for paragraph in doc.paragraphs if paragraph.text)
    return ''


def extract_skills(text):
    if not text:
        return []
    doc = nlp(text.lower())
    skills = []
    for ent in doc.ents:
        if ent.label_ in {'ORG', 'PRODUCT', 'PERSON'}:
            continue
        skills.append(ent.text)
    tokens = [token.lemma_.lower() for token in doc if token.is_alpha and token.text.lower() not in STOP_WORDS]
    skill_candidates = set(tokens)
    skill_candidates.update(skills)
    return sorted(skill_candidates)[:20]


def compare_resume_to_job(resume_text, job_description):
    if not resume_text or not job_description:
        return 0, [], []
    texts = [resume_text, job_description]
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(texts)
    score = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0] * 100
    score = round(float(score), 2)

    resume_skills = set(extract_skills(resume_text))
    job_skills = set(extract_skills(job_description))
    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)
    return score, matched, missing
