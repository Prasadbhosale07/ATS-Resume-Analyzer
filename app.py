"""
Flask Web Application for ATS Resume Analyzer
Provides a web interface for resume analysis
Developed by: Prasad Bhosale
"""

from flask import Flask, render_template, request, jsonify
from ats_analyzer import ATSAnalyzer
import os

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Initialize analyzer
analyzer = ATSAnalyzer()


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    """Analyze resume endpoint"""
    try:
        # Get data from request
        resume_text = request.form.get('resume_text', '')
        job_description = request.form.get('job_description', '')
        
        if not resume_text:
            return jsonify({'error': 'Resume text is required'}), 400
        
        # Generate analysis
        analysis = analyzer.calculate_ats_score(resume_text, job_description if job_description else None)
        report = analyzer.generate_report(resume_text, job_description if job_description else None)
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'report': report
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for programmatic access"""
    try:
        data = request.get_json()
        
        resume_text = data.get('resume_text', '')
        job_description = data.get('job_description', '')
        
        if not resume_text:
            return jsonify({'error': 'resume_text is required'}), 400
        
        analysis = analyzer.calculate_ats_score(resume_text, job_description if job_description else None)
        report = analyzer.generate_report(resume_text, job_description if job_description else None)
        
        return jsonify({
            'success': True,
            'ats_score': analysis['total_score'],
            'component_scores': analysis['component_scores'],
            'skills_found': analysis['skills_found'],
            'missing_keywords': analysis['missing_keywords'],
            'formatting_issues': analysis['formatting_issues'],
            'full_report': report
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    print("Starting ATS Resume Analyzer...")
    print("Access the application at: http://localhost:8080")
    app.run(debug=True, host='localhost', port=8080)