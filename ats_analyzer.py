"""
ATS Resume Analyzer - Advanced Applicant Tracking System
Analyzes resumes and provides ATS scores with detailed feedback
"""

import re
from collections import Counter
from typing import Dict, List, Tuple
import string


class ATSAnalyzer:
    """Main ATS Resume Analyzer class"""
    
    def __init__(self):
        self.common_sections = [
            'experience', 'education', 'skills', 'projects', 
            'certifications', 'summary', 'objective', 'work history',
            'professional experience', 'technical skills', 'achievements'
        ]
        
        self.action_verbs = [
            'achieved', 'managed', 'led', 'developed', 'created', 'designed',
            'implemented', 'increased', 'decreased', 'improved', 'optimized',
            'automated', 'built', 'delivered', 'executed', 'launched',
            'analyzed', 'collaborated', 'coordinated', 'directed', 'established',
            'generated', 'initiated', 'maintained', 'negotiated', 'oversaw',
            'planned', 'produced', 'reduced', 'resolved', 'streamlined',
            'transformed', 'upgraded', 'validated', 'architected', 'engineered'
        ]
        
        self.ats_unfriendly_elements = [
            'tables', 'images', 'graphics', 'columns', 'text boxes',
            'headers/footers', 'special characters', 'fancy fonts'
        ]

    def extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Convert to lowercase and remove punctuation
        text = text.lower()
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # Split into words
        words = text.split()
        
        # Filter out common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                     'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
                     'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
                     'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that',
                     'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'}
        
        keywords = [word for word in words if word not in stop_words and len(word) > 2]
        
        return keywords

    def extract_skills(self, text: str) -> List[str]:
        """Extract technical and professional skills"""
        text_lower = text.lower()
        
        # Common technical skills to look for
        tech_skills = [
            'python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php', 'swift', 'kotlin',
            'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring', 'express',
            'sql', 'mysql', 'postgresql', 'mongodb', 'oracle', 'redis', 'cassandra',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'ci/cd',
            'machine learning', 'deep learning', 'ai', 'data science', 'nlp', 'computer vision',
            'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'hadoop', 'spark',
            'html', 'css', 'bootstrap', 'tailwind', 'sass', 'rest api', 'graphql',
            'agile', 'scrum', 'jira', 'project management', 'leadership', 'communication',
            'problem solving', 'analytical', 'team collaboration', 'testing', 'debugging'
        ]
        
        found_skills = []
        for skill in tech_skills:
            if skill in text_lower:
                found_skills.append(skill)
        
        return found_skills

    def calculate_keyword_match(self, resume_text: str, job_desc: str) -> Tuple[float, List[str], List[str]]:
        """Calculate keyword match percentage between resume and job description"""
        if not job_desc:
            return 0.0, [], []
        
        resume_keywords = set(self.extract_keywords(resume_text))
        job_keywords = set(self.extract_keywords(job_desc))
        
        # Find matching and missing keywords
        matching_keywords = resume_keywords.intersection(job_keywords)
        missing_keywords = job_keywords - resume_keywords
        
        # Calculate match percentage
        if len(job_keywords) > 0:
            match_percentage = (len(matching_keywords) / len(job_keywords)) * 100
        else:
            match_percentage = 0.0
        
        return match_percentage, list(matching_keywords), list(missing_keywords)[:20]  # Top 20 missing

    def check_sections(self, resume_text: str) -> Dict[str, bool]:
        """Check for presence of important resume sections"""
        text_lower = resume_text.lower()
        sections_found = {}
        
        for section in self.common_sections:
            sections_found[section] = section in text_lower
        
        return sections_found

    def check_action_verbs(self, resume_text: str) -> Tuple[int, List[str]]:
        """Count and identify action verbs used"""
        text_lower = resume_text.lower()
        verbs_found = []
        
        for verb in self.action_verbs:
            if verb in text_lower:
                verbs_found.append(verb)
        
        return len(verbs_found), verbs_found

    def check_formatting_issues(self, resume_text: str) -> List[str]:
        """Detect potential ATS-unfriendly formatting"""
        issues = []
        
        # Check for special characters that might cause issues
        special_chars = re.findall(r'[^\w\s\-\.,;:()\n\r]', resume_text)
        if len(special_chars) > 10:
            issues.append("Contains many special characters that may not parse correctly")
        
        # Check for extremely long lines (might indicate tables or columns)
        lines = resume_text.split('\n')
        long_lines = [line for line in lines if len(line) > 200]
        if len(long_lines) > 3:
            issues.append("Contains very long lines - may indicate table or column formatting")
        
        # Check for bullet point consistency
        if '•' in resume_text and '-' in resume_text:
            issues.append("Inconsistent bullet point styles detected")
        
        # Check for email and phone in standard format
        if not re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_text):
            issues.append("Email address not found or not in standard format")
        
        return issues

    def calculate_ats_score(self, resume_text: str, job_desc: str = None) -> Dict:
        """Calculate comprehensive ATS score"""
        
        # Initialize score components
        scores = {
            'keyword_match': 0,
            'skills_score': 0,
            'sections_score': 0,
            'action_verbs_score': 0,
            'formatting_score': 0
        }
        
        # 1. Keyword matching (30 points)
        if job_desc:
            keyword_match_pct, matching_kw, missing_kw = self.calculate_keyword_match(resume_text, job_desc)
            scores['keyword_match'] = (keyword_match_pct / 100) * 30
        else:
            scores['keyword_match'] = 15  # Default score if no job description
            matching_kw = []
            missing_kw = []
        
        # 2. Skills relevance (25 points)
        skills_found = self.extract_skills(resume_text)
        if job_desc:
            job_skills = self.extract_skills(job_desc)
            matching_skills = set(skills_found).intersection(set(job_skills))
            if len(job_skills) > 0:
                skills_match_pct = (len(matching_skills) / len(job_skills)) * 100
                scores['skills_score'] = (skills_match_pct / 100) * 25
            else:
                scores['skills_score'] = 12.5
        else:
            scores['skills_score'] = len(skills_found) * 0.5  # 0.5 point per skill, max 25
            scores['skills_score'] = min(scores['skills_score'], 25)
        
        # 3. Resume sections (20 points)
        sections = self.check_sections(resume_text)
        essential_sections = ['experience', 'education', 'skills']
        sections_present = sum([1 for s in essential_sections if sections.get(s, False)])
        scores['sections_score'] = (sections_present / len(essential_sections)) * 20
        
        # 4. Action verbs (15 points)
        verb_count, verbs_found = self.check_action_verbs(resume_text)
        scores['action_verbs_score'] = min(verb_count * 1.5, 15)  # 1.5 points per verb, max 15
        
        # 5. Formatting (10 points)
        formatting_issues = self.check_formatting_issues(resume_text)
        scores['formatting_score'] = max(10 - (len(formatting_issues) * 2), 0)
        
        # Calculate total score
        total_score = sum(scores.values())
        
        return {
            'total_score': round(total_score, 1),
            'component_scores': scores,
            'skills_found': skills_found,
            'matching_keywords': matching_kw,
            'missing_keywords': missing_kw,
            'sections': sections,
            'action_verbs': verbs_found,
            'formatting_issues': formatting_issues
        }

    def generate_report(self, resume_text: str, job_desc: str = None) -> str:
        """Generate comprehensive ATS analysis report"""
        
        analysis = self.calculate_ats_score(resume_text, job_desc)
        
        report = []
        report.append("=" * 80)
        report.append("ATS RESUME ANALYSIS REPORT")
        report.append("=" * 80)
        report.append("")
        
        # ATS Score
        score = analysis['total_score']
        report.append(f"📊 ATS SCORE: {score}/100")
        report.append("")
        
        # Score interpretation
        if score >= 80:
            report.append("✅ EXCELLENT - Your resume is highly ATS-optimized")
        elif score >= 60:
            report.append("⚠️  GOOD - Your resume will likely pass ATS but needs improvement")
        elif score >= 40:
            report.append("⚠️  FAIR - Your resume may struggle with ATS systems")
        else:
            report.append("❌ POOR - Your resume needs significant improvements for ATS")
        report.append("")
        
        # Component Scores
        report.append("-" * 80)
        report.append("SCORE BREAKDOWN:")
        report.append("-" * 80)
        scores = analysis['component_scores']
        report.append(f"  Keyword Match:      {scores['keyword_match']:.1f}/30")
        report.append(f"  Skills Relevance:   {scores['skills_score']:.1f}/25")
        report.append(f"  Resume Sections:    {scores['sections_score']:.1f}/20")
        report.append(f"  Action Verbs:       {scores['action_verbs_score']:.1f}/15")
        report.append(f"  Formatting:         {scores['formatting_score']:.1f}/10")
        report.append("")
        
        # Strengths
        report.append("-" * 80)
        report.append("💪 STRENGTHS:")
        report.append("-" * 80)
        strengths = []
        
        if scores['keyword_match'] >= 20:
            strengths.append("Strong keyword alignment with job description")
        if scores['skills_score'] >= 18:
            strengths.append("Excellent technical skills coverage")
        if scores['sections_score'] >= 15:
            strengths.append("Well-structured with all essential sections")
        if scores['action_verbs_score'] >= 10:
            strengths.append("Good use of action verbs and achievement-oriented language")
        if scores['formatting_score'] >= 8:
            strengths.append("ATS-friendly formatting")
        
        if analysis['skills_found']:
            strengths.append(f"Identified {len(analysis['skills_found'])} relevant skills")
        
        if strengths:
            for strength in strengths:
                report.append(f"  ✓ {strength}")
        else:
            report.append("  - Limited strengths identified. Focus on improvements below.")
        report.append("")
        
        # Weaknesses
        report.append("-" * 80)
        report.append("⚠️  WEAKNESSES:")
        report.append("-" * 80)
        weaknesses = []
        
        if scores['keyword_match'] < 15:
            weaknesses.append("Low keyword match with job description")
        if scores['skills_score'] < 12:
            weaknesses.append("Insufficient technical skills mentioned")
        if scores['sections_score'] < 10:
            weaknesses.append("Missing essential resume sections")
        if scores['action_verbs_score'] < 7:
            weaknesses.append("Weak use of action verbs - sounds passive")
        if scores['formatting_score'] < 6:
            weaknesses.append("Formatting issues that may cause ATS parsing problems")
        
        if weaknesses:
            for weakness in weaknesses:
                report.append(f"  ✗ {weakness}")
        else:
            report.append("  - No major weaknesses detected!")
        report.append("")
        
        # Skills Analysis
        if analysis['skills_found']:
            report.append("-" * 80)
            report.append("🔧 SKILLS DETECTED:")
            report.append("-" * 80)
            for i, skill in enumerate(analysis['skills_found'][:15], 1):
                report.append(f"  {i}. {skill.title()}")
            if len(analysis['skills_found']) > 15:
                report.append(f"  ... and {len(analysis['skills_found']) - 15} more")
            report.append("")
        
        # Missing Keywords
        if job_desc and analysis['missing_keywords']:
            report.append("-" * 80)
            report.append("❌ MISSING KEYWORDS (from Job Description):")
            report.append("-" * 80)
            report.append("  Add these keywords to improve your match:")
            for i, keyword in enumerate(analysis['missing_keywords'][:15], 1):
                report.append(f"  {i}. {keyword}")
            report.append("")
        
        # Section Analysis
        report.append("-" * 80)
        report.append("📋 SECTION ANALYSIS:")
        report.append("-" * 80)
        essential = ['experience', 'education', 'skills']
        for section in essential:
            status = "✓ Found" if analysis['sections'].get(section, False) else "✗ Missing"
            report.append(f"  {status}: {section.upper()}")
        report.append("")
        
        # Formatting Issues
        if analysis['formatting_issues']:
            report.append("-" * 80)
            report.append("🔧 FORMATTING ISSUES:")
            report.append("-" * 80)
            for i, issue in enumerate(analysis['formatting_issues'], 1):
                report.append(f"  {i}. {issue}")
            report.append("")
        
        # Recommendations
        report.append("-" * 80)
        report.append("💡 IMPROVEMENT RECOMMENDATIONS:")
        report.append("-" * 80)
        
        recommendations = []
        
        if scores['keyword_match'] < 20:
            recommendations.append("Add more keywords from the job description naturally throughout your resume")
        
        if scores['skills_score'] < 18:
            recommendations.append("Include more relevant technical skills in a dedicated Skills section")
        
        if scores['sections_score'] < 15:
            recommendations.append("Add missing sections: Professional Summary, Certifications, Projects")
        
        if scores['action_verbs_score'] < 10:
            recommendations.append("Use stronger action verbs: Led, Developed, Implemented, Achieved, Optimized")
            recommendations.append("Quantify achievements with numbers, percentages, and metrics")
        
        if analysis['formatting_issues']:
            recommendations.append("Fix formatting issues: Use simple formatting, avoid tables/columns")
            recommendations.append("Save resume as .docx or .pdf (ATS-compatible format)")
        
        recommendations.extend([
            "Use standard section headings (Experience, Education, Skills)",
            "Include keywords naturally in context, not just as lists",
            "Tailor resume to each job application",
            "Use industry-standard job titles and terminology",
            "Keep formatting simple: standard fonts, no graphics/images"
        ])
        
        for i, rec in enumerate(recommendations, 1):
            report.append(f"  {i}. {rec}")
        report.append("")
        
        # Action Verbs Suggestions
        if len(analysis['action_verbs']) < 10:
            report.append("-" * 80)
            report.append("📝 RECOMMENDED ACTION VERBS TO USE:")
            report.append("-" * 80)
            suggested_verbs = [v for v in self.action_verbs if v not in analysis['action_verbs']]
            for i, verb in enumerate(suggested_verbs[:20], 1):
                report.append(f"  {i}. {verb.title()}")
            report.append("")
        
        report.append("=" * 80)
        report.append("END OF REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)


# Example usage
if __name__ == "__main__":
    analyzer = ATSAnalyzer()
    
    # Sample resume
    sample_resume = """
    Prasad Bhosale
    Software Engineer
    Email:bhosaleprasad2004@email.com | Phone: 8855964497
    
    PROFESSIONAL SUMMARY
    Intern at TechnoWorld Softwares as Jr. Data Scientiest 
    
    EXPERIENCE
    Intern at Technoworld Softwares (2025-Present)
    - Developed web applications using Python and Django
    - Worked on database optimization
    - Created ML Models
    
    EDUCATION
    Master of Computer Aplications
    KIT's IMER, 2026
    
    SKILLS
    Python, JavaScript, SQL, Git, Docker
    """
    
    # Sample job description
    sample_job = """
    We are looking for a Senior Software Engineer with strong Python skills.
    Must have experience with Django, Flask, React, and cloud platforms like AWS.
    Required: 5+ years experience, leadership skills, Agile methodology.
    Preferred: Docker, Kubernetes, CI/CD, machine learning.
    """
    
    # Generate report
    report = analyzer.generate_report(sample_resume, sample_job)
    print(report)