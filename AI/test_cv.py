"""
Test CV Analyzer
"""
import sys
import os
import json
import glob

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from AI.cv_analyzer import CVAnalyzer


def find_cv_files(directory: str = "test_data") -> list:
    """Auto-detect CV files in directory"""
    if not os.path.exists(directory):
        return []
    
    # Search for common CV file types
    patterns = [
        os.path.join(directory, "*.pdf"),
        os.path.join(directory, "*.docx"),
        os.path.join(directory, "*.txt"),
        os.path.join(directory, "*.doc")
    ]
    
    cv_files = []
    for pattern in patterns:
        cv_files.extend(glob.glob(pattern))
    
    return cv_files


def test_cv_analysis(cv_path: str):
    """Test CV analysis"""
    print("\n" + "="*60)
    print("🧪 CV ANALYZER TEST")
    print("="*60)
    
    print(f"\n📄 Analyzing CV: {cv_path}")
    
    if not os.path.exists(cv_path):
        print(f"❌ File not found: {cv_path}")
        return
    
    try:
        # Initialize analyzer
        analyzer = CVAnalyzer()
        print("✓ CV Analyzer initialized")
        
        # Analyze CV
        print("\n⏳ Analyzing CV (this may take 30-60 seconds)...")
        cv_data = analyzer.analyze_cv(cv_path)
        
        print("\n" + "="*60)
        print("📊 CV ANALYSIS RESULTS")
        print("="*60)
        
        # Personal Info
        print("\n👤 PERSONAL INFORMATION:")
        print(json.dumps(cv_data.get('personal_info', {}), indent=2))
        
        # Skills
        print("\n💡 SKILLS:")
        skills = cv_data.get('skills', {})
        print(f"  Technical: {skills.get('technical_skills', [])}")
        print(f"  Soft: {skills.get('soft_skills', [])}")
        
        # Experience
        print("\n💼 EXPERIENCE:")
        experiences = cv_data.get('experience', [])
        if experiences:
            for i, exp in enumerate(experiences, 1):
                print(f"\n  {i}. {exp.get('position', 'N/A')} at {exp.get('company', 'N/A')}")
                print(f"     Duration: {exp.get('duration', 'N/A')}")
                responsibilities = exp.get('responsibilities', [])
                if responsibilities:
                    print(f"     Responsibilities: {len(responsibilities)} items")
                    for j, resp in enumerate(responsibilities[:3], 1):
                        print(f"       - {resp}")
        else:
            print("  No experience data extracted")
        
        # Education
        print("\n🎓 EDUCATION:")
        education = cv_data.get('education', [])
        if education:
            for i, edu in enumerate(education, 1):
                print(f"  {i}. {edu.get('degree', 'N/A')} from {edu.get('institution', 'N/A')}")
                print(f"     Duration: {edu.get('duration', 'N/A')}")
                if edu.get('gpa'):
                    print(f"     GPA: {edu.get('gpa')}")
        else:
            print("  No education data extracted")
        
        # Summary
        print("\n📝 PROFESSIONAL SUMMARY:")
        summary = cv_data.get('summary', 'N/A')
        print(f"  {summary[:300]}..." if len(summary) > 300 else f"  {summary}")
        
        print("\n" + "="*60)
        print("✅ CV ANALYSIS COMPLETE!")
        print("="*60)
        
        # Save results
        base_name = os.path.splitext(os.path.basename(cv_path))[0]
        output_file = os.path.join(os.path.dirname(cv_path), f"{base_name}_analysis.json")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(cv_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Results saved to: {output_file}")
        
    except Exception as e:
        print(f"\n❌ CV Analysis failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Check if file path provided
    if len(sys.argv) > 1:
        cv_path = sys.argv[1]
        test_cv_analysis(cv_path)
    else:
        # Auto-detect CV files
        print("\n🔍 Auto-detecting CV files in test_data/...")
        cv_files = find_cv_files("test_data")
        
        if not cv_files:
            print("❌ No CV files found in test_data/")
            print("\nSupported formats: .pdf, .docx, .txt, .doc")
            print("\nPlease add a CV file to test_data/ folder or specify path:")
            print("  python test_cv.py 'path/to/your_cv.pdf'")
        elif len(cv_files) == 1:
            # Only one file found - analyze it
            print(f"✓ Found 1 CV file: {cv_files[0]}")
            test_cv_analysis(cv_files[0])
        else:
            # Multiple files found - let user choose
            print(f"✓ Found {len(cv_files)} CV files:\n")
            for i, file in enumerate(cv_files, 1):
                file_size = os.path.getsize(file) / 1024  # KB
                print(f"  {i}. {os.path.basename(file)} ({file_size:.1f} KB)")
            
            try:
                choice = input("\n📋 Enter number to analyze (or 'all' for all files): ").strip()
                
                if choice.lower() == 'all':
                    for cv_file in cv_files:
                        test_cv_analysis(cv_file)
                        print("\n" + "="*60 + "\n")
                else:
                    idx = int(choice) - 1
                    if 0 <= idx < len(cv_files):
                        test_cv_analysis(cv_files[idx])
                    else:
                        print("❌ Invalid choice")
            except (ValueError, KeyboardInterrupt):
                print("\n❌ Cancelled")
