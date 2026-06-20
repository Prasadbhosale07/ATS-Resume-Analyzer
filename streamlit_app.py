"""
Streamlit Web Application for ATS Resume Analyzer Developed by Prasad Bhosale
Alternative modern UI using Streamlit
Run with: streamlit run streamlit_app.py
"""

import streamlit as st
from ats_analyzer import ATSAnalyzer
import plotly.graph_objects as go


# Page config
st.set_page_config(
    page_title="ATS Resume Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    .stTextArea textarea {
        font-family: 'Courier New', monospace;
    }
    </style>
""", unsafe_allow_html=True)


def create_score_gauge(score):
    """Create a gauge chart for ATS score"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "ATS Score", 'font': {'size': 24}},
        delta={'reference': 60, 'increasing': {'color': "green"}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': "darkblue"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 40], 'color': '#ffcccc'},
                {'range': [40, 60], 'color': '#fff4cc'},
                {'range': [60, 80], 'color': '#e6f3ff'},
                {'range': [80, 100], 'color': '#ccffcc'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    
    return fig


def create_component_chart(scores):
    """Create bar chart for component scores"""
    categories = ['Keyword\nMatch\n(30)', 'Skills\nRelevance\n(25)', 
                  'Resume\nSections\n(20)', 'Action\nVerbs\n(15)', 'Formatting\n(10)']
    values = [
        scores['keyword_match'],
        scores['skills_score'],
        scores['sections_score'],
        scores['action_verbs_score'],
        scores['formatting_score']
    ]
    max_values = [30, 25, 20, 15, 10]
    
    fig = go.Figure()
    
    # Add bars
    fig.add_trace(go.Bar(
        x=categories,
        y=values,
        name='Your Score',
        marker_color='rgb(102, 126, 234)',
        text=[f'{v:.1f}' for v in values],
        textposition='auto',
    ))
    
    # Add max value reference
    fig.add_trace(go.Bar(
        x=categories,
        y=max_values,
        name='Max Score',
        marker_color='rgba(200, 200, 200, 0.3)',
        showlegend=True
    ))
    
    fig.update_layout(
        title='Score Breakdown by Component',
        yaxis_title='Points',
        barmode='overlay',
        height=400
    )
    
    return fig


def main():
    # Header
    st.title("🎯 ATS Resume Analyzer")
    st.markdown("### AI-Powered Resume Optimization Tool")
    
    # Sidebar
    with st.sidebar:
        st.header("ℹ️ About")
        st.info(
            """
            This tool analyzes your resume using ATS (Applicant Tracking System) 
            best practices and provides:
            
            - ATS compatibility score
            - Keyword matching analysis
            - Skills detection
            - Formatting recommendations
            - Actionable improvement tips
            """
        )
        
        st.header("📋 How to Use")
        st.markdown(
            """
            1. Paste your resume text
            2. (Optional) Paste job description
            3. Click 'Analyze Resume'
            4. Review your score and recommendations
            """
        )
        
        st.header("🎓 ATS Tips")
        st.markdown(
            """
            - Use standard section headings
            - Include relevant keywords naturally
            - Use simple formatting (no tables/columns)
            - Quantify achievements with numbers
            - Use strong action verbs
            - Save as .docx or .pdf
            """
        )
    
    # Main content
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 Resume Text *")
        resume_text = st.text_area(
            "Paste your complete resume here",
            height=400,
            placeholder="""Example:
Prasad Bhosale
Data Scientiest
Email: bhosaleprasad2004@email.com

EXPERIENCE
Intern at Technoworld Softwares (2025-Present)
- Developed web applications using Python and Django
- Worked on database optimization
- Created ML Models

EDUCATION
Master of Computer Application
KIT's IMER, 2026

SKILLS
Python, JavaScript, React, SQL, Docker, AWS
            """,
            key="resume"
        )
    
    with col2:
        st.subheader("💼 Job Description (Optional)")
        job_desc = st.text_area(
            "Paste the job description for better keyword matching",
            height=400,
            placeholder="""Example:
We are seeking a Senior Software Engineer with:
- 5+ years of Python development experience
- Strong Django and Flask skills
- Experience with React and modern frontend
- AWS cloud platform expertise
- Docker and Kubernetes knowledge
- Leadership and team management skills
            """,
            key="job_desc"
        )
    
    # Analyze button
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        analyze_btn = st.button("🚀 Analyze Resume", type="primary", use_container_width=True)
    
    # Analysis
    if analyze_btn:
        if not resume_text.strip():
            st.error("❌ Please enter your resume text")
            return
        
        with st.spinner("🔍 Analyzing your resume..."):
            # Initialize analyzer
            analyzer = ATSAnalyzer()
            
            # Run analysis
            analysis = analyzer.calculate_ats_score(
                resume_text, 
                job_desc if job_desc.strip() else None
            )
            report = analyzer.generate_report(
                resume_text,
                job_desc if job_desc.strip() else None
            )
        
        # Display results
        st.markdown("---")
        st.header("📊 Analysis Results")
        
        # Score gauge
        col1, col2 = st.columns([1, 2])
        
        with col1:
            score = analysis['total_score']
            st.plotly_chart(create_score_gauge(score), use_container_width=True)
            
            # Score interpretation
            if score >= 80:
                st.success("✅ Excellent! Highly ATS-optimized")
            elif score >= 60:
                st.warning("⚠️ Good! Some improvements needed")
            elif score >= 40:
                st.warning("⚠️ Fair - Needs improvement")
            else:
                st.error("❌ Poor - Major improvements required")
        
        with col2:
            st.plotly_chart(create_component_chart(analysis['component_scores']), use_container_width=True)
        
        # Detailed metrics
        st.markdown("---")
        st.subheader("🔍 Detailed Metrics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Skills Found",
                len(analysis['skills_found']),
                help="Number of relevant skills detected"
            )
            if analysis['skills_found']:
                with st.expander("View Skills"):
                    for skill in analysis['skills_found'][:20]:
                        st.write(f"✓ {skill.title()}")
        
        with col2:
            st.metric(
                "Action Verbs",
                len(analysis['action_verbs']),
                help="Strong action verbs used"
            )
            if analysis['action_verbs']:
                with st.expander("View Action Verbs"):
                    for verb in analysis['action_verbs'][:20]:
                        st.write(f"✓ {verb.title()}")
        
        with col3:
            st.metric(
                "Formatting Issues",
                len(analysis['formatting_issues']),
                delta=f"-{len(analysis['formatting_issues'])}",
                delta_color="inverse",
                help="Issues affecting ATS parsing"
            )
            if analysis['formatting_issues']:
                with st.expander("View Issues"):
                    for issue in analysis['formatting_issues']:
                        st.write(f"⚠️ {issue}")
        
        # Missing keywords
        if job_desc.strip() and analysis['missing_keywords']:
            st.markdown("---")
            st.subheader("❌ Missing Keywords")
            st.write("Add these keywords from the job description:")
            
            # Display in columns
            cols = st.columns(3)
            for i, keyword in enumerate(analysis['missing_keywords'][:15]):
                with cols[i % 3]:
                    st.write(f"• {keyword}")
        
        # Full report
        st.markdown("---")
        st.subheader("📋 Detailed Analysis Report")
        st.text_area(
            "Complete Report",
            value=report,
            height=400,
            key="report"
        )
        
        # Download button
        st.download_button(
            label="📥 Download Report",
            data=report,
            file_name="ats_resume_analysis.txt",
            mime="text/plain"
        )


if __name__ == '__main__':
    main()