"""
Command Line Interface for ATS Resume Analyzer
Usage: python cli.py --resume resume.txt [--job job.txt] [--output report.txt]
"""

import argparse
import sys
from ats_analyzer import ATSAnalyzer


def read_file(filepath):
    """Read text from file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: File '{filepath}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}")
        sys.exit(1)


def save_report(report, filepath):
    """Save report to file"""
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"\n✅ Report saved to: {filepath}")
    except Exception as e:
        print(f"Error saving report: {e}")


def main():
    parser = argparse.ArgumentParser(
        description='ATS Resume Analyzer - Analyze your resume for ATS compatibility',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --resume my_resume.txt
  python cli.py --resume my_resume.txt --job job_description.txt
  python cli.py --resume my_resume.txt --job job_description.txt --output report.txt
  python cli.py --text "Your resume text here"
        """
    )
    
    parser.add_argument(
        '--resume', '-r',
        help='Path to resume text file',
        type=str
    )
    
    parser.add_argument(
        '--job', '-j',
        help='Path to job description text file (optional)',
        type=str,
        default=None
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Path to save the analysis report (optional)',
        type=str,
        default=None
    )
    
    parser.add_argument(
        '--text', '-t',
        help='Resume text as string (alternative to --resume)',
        type=str,
        default=None
    )
    
    parser.add_argument(
        '--score-only', '-s',
        help='Show only the ATS score',
        action='store_true'
    )
    
    args = parser.parse_args()
    
    # Validate input
    if not args.resume and not args.text:
        parser.print_help()
        print("\n❌ Error: Either --resume or --text is required")
        sys.exit(1)
    
    # Get resume text
    if args.text:
        resume_text = args.text
    else:
        resume_text = read_file(args.resume)
    
    # Get job description if provided
    job_desc = None
    if args.job:
        job_desc = read_file(args.job)
    
    # Initialize analyzer
    print("\n🔍 Analyzing your resume...\n")
    analyzer = ATSAnalyzer()
    
    # Run analysis
    if args.score_only:
        analysis = analyzer.calculate_ats_score(resume_text, job_desc)
        score = analysis['total_score']
        print(f"ATS Score: {score}/100")
    else:
        report = analyzer.generate_report(resume_text, job_desc)
        print(report)
        
        # Save to file if requested
        if args.output:
            save_report(report, args.output)


if __name__ == '__main__':
    main()