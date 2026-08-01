import os
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from app.database import get_db_connection
from app.utils import allowed_file, hash_password, verify_password, save_upload, extract_text_from_resume, extract_skills, compare_resume_to_job
from werkzeug.utils import secure_filename


def register_routes(app):
    @app.route('/')
    def index():
        if 'user_id' in session:
            return redirect(url_for('dashboard'))
        return redirect(url_for('login'))

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            if user and verify_password(password, user['password_hash']):
                session['user_id'] = user['id']
                session['username'] = user['username']
                return redirect(url_for('dashboard'))
            flash('Invalid credentials', 'danger')
        return render_template('login.html')

    @app.route('/logout')
    def logout():
        session.clear()
        return redirect(url_for('login'))

    @app.route('/dashboard')
    def dashboard():
        if 'user_id' not in session:
            return redirect(url_for('login'))
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT COUNT(*) as total_candidates FROM candidates')
        total_candidates = cursor.fetchone()['total_candidates']
        cursor.execute('SELECT COUNT(*) as total_jobs FROM jobs')
        total_jobs = cursor.fetchone()['total_jobs']
        cursor.execute('SELECT AVG(score) as avg_score FROM screening_results')
        avg_score = cursor.fetchone()['avg_score'] or 0
        cursor.execute('SELECT c.id, c.name, c.email, sr.score FROM screening_results sr JOIN candidates c ON c.id = sr.candidate_id ORDER BY sr.score DESC LIMIT 10')
        top_candidates = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('dashboard.html', total_candidates=total_candidates, total_jobs=total_jobs, avg_score=round(avg_score, 2), top_candidates=top_candidates)

    @app.route('/jobs', methods=['GET', 'POST'])
    def jobs():
        if 'user_id' not in session:
            return redirect(url_for('login'))
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        if request.method == 'POST':
            title = request.form['title']
            description = request.form['description']
            cursor.execute('INSERT INTO jobs (title, description) VALUES (%s, %s)', (title, description))
            flash('Job created', 'success')
        cursor.execute('SELECT * FROM jobs ORDER BY created_at DESC')
        jobs_list = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('jobs.html', jobs=jobs_list)

    @app.route('/jobs/delete/<int:job_id>', methods=['POST'])
    def delete_job(job_id):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM jobs WHERE id = %s', (job_id,))
        cursor.close()
        conn.close()
        flash('Job deleted', 'success')
        return redirect(url_for('jobs'))

    @app.route('/candidates', methods=['GET', 'POST'])
    def candidates():
        if 'user_id' not in session:
            return redirect(url_for('login'))
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        if request.method == 'POST':
            name = request.form['name']
            email = request.form['email']
            phone = request.form['phone']
            cursor.execute('INSERT INTO candidates (name, email, phone) VALUES (%s, %s, %s)', (name, email, phone))
            candidate_id = cursor.lastrowid
            cursor.close()
            conn.close()
            flash('Candidate added', 'success')
            return redirect(url_for('candidates'))
        cursor.execute('SELECT * FROM candidates ORDER BY created_at DESC')
        candidates_list = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('candidates.html', candidates=candidates_list)

    @app.route('/candidates/delete/<int:candidate_id>', methods=['POST'])
    def delete_candidate(candidate_id):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM candidates WHERE id = %s', (candidate_id,))
        cursor.close()
        conn.close()
        flash('Candidate deleted', 'success')
        return redirect(url_for('candidates'))

    @app.route('/upload', methods=['GET', 'POST'])
    def upload_resume():
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if request.method == 'POST':
            candidate_id = request.form.get('candidate_id')
            job_id = request.form.get('job_id')
            file = request.files.get('resume')
            if not candidate_id or not job_id or not file or file.filename == '':
                flash('Please provide candidate, job and a resume file.', 'danger')
                return redirect(url_for('upload_resume'))
            if not allowed_file(file.filename):
                flash('Only PDF and DOCX files are allowed.', 'danger')
                return redirect(url_for('upload_resume'))
            try:
                unique_name, path = save_upload(file)
                text = extract_text_from_resume(path)
                skills = extract_skills(text)
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute('INSERT INTO resumes (candidate_id, file_name, file_path, extracted_text, skills) VALUES (%s, %s, %s, %s, %s)', (candidate_id, file.filename, path, text, ','.join(skills)))
                resume_id = cursor.lastrowid
                cursor.execute('SELECT title, description FROM jobs WHERE id = %s', (job_id,))
                job = cursor.fetchone()
                if job:
                    score, matched, missing = compare_resume_to_job(text, job[1])
                    report_path = ''
                    try:
                        from reportlab.lib.pagesizes import letter
                        from reportlab.pdfgen import canvas
                        report_name = f"report_{candidate_id}_{job_id}.pdf"
                        report_path = os.path.join(current_app.config['UPLOAD_FOLDER'], report_name)
                        pdf = canvas.Canvas(report_path, pagesize=letter)
                        pdf.setTitle(f"Screening Report for {candidate_id}")
                        pdf.drawString(50, 760, f"Candidate ID: {candidate_id}")
                        pdf.drawString(50, 740, f"Job: {job[0]}")
                        pdf.drawString(50, 720, f"Score: {score}%")
                        pdf.drawString(50, 700, f"Matched Skills: {', '.join(matched)}")
                        pdf.drawString(50, 680, f"Missing Skills: {', '.join(missing)}")
                        pdf.save()
                    except Exception:
                        report_path = ''
                    cursor.execute('INSERT INTO screening_results (candidate_id, job_id, score, matched_skills, missing_skills, report_path) VALUES (%s, %s, %s, %s, %s, %s)', (candidate_id, job_id, score, ','.join(matched), ','.join(missing), report_path))
                cursor.close()
                conn.close()
                flash('Resume uploaded and screened successfully.', 'success')
            except Exception as exc:
                flash(f'Upload failed: {exc}', 'danger')
            return redirect(url_for('upload_resume'))
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM candidates ORDER BY name')
        candidates_list = cursor.fetchall()
        cursor.execute('SELECT * FROM jobs ORDER BY title')
        jobs_list = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('upload.html', candidates=candidates_list, jobs=jobs_list)

    @app.route('/results')
    def results():
        if 'user_id' not in session:
            return redirect(url_for('login'))
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('''
            SELECT sr.id, c.name, j.title, sr.score, sr.matched_skills, sr.missing_skills, sr.report_path
            FROM screening_results sr
            JOIN candidates c ON c.id = sr.candidate_id
            JOIN jobs j ON j.id = sr.job_id
            ORDER BY sr.score DESC
        ''')
        results_list = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('results.html', results=results_list)

    @app.route('/reports/<int:result_id>')
    def download_report(result_id):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM screening_results WHERE id = %s', (result_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        if result and result['report_path']:
            return redirect(url_for('static', filename='uploads/' + os.path.basename(result['report_path'])))
        flash('No report available', 'danger')
        return redirect(url_for('results'))
