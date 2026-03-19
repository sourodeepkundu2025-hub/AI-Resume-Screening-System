"""
AI Resume Screening System for Nutrabay
Evaluates resumes against job descriptions using Claude AI
"""

import json
import os
from anthropic import Anthropic

# Initialize Anthropic client
client = Anthropic()

# Sample Job Description (can be replaced with any JD)
SAMPLE_JD = """
Position: Senior Python Developer
Company: Nutrabay

Requirements:
- 5+ years of Python development experience
- Strong expertise in Django/FastAPI frameworks
- Database design (PostgreSQL, MongoDB)
- RESTful API development
- Cloud deployment (AWS/GCP)
- Unit testing and CI/CD pipelines
- Team leadership experience

Nice to Have:
- Machine Learning experience
- Microservices architecture
- Docker & Kubernetes
- Agile/Scrum experience
"""

# Sample Resumes (realistic examples)
SAMPLE_RESUMES = {
    "Candidate_A": """
NAME: Raj Patel
EXPERIENCE:
- Senior Developer at TechCorp (3 years) - Python, Django, PostgreSQL, AWS
- Python Developer at StartupXYZ (2 years) - Django, REST APIs, MySQL
- Junior Developer at WebAgency (1.5 years) - HTML, CSS, JavaScript

EDUCATION: B.Tech Computer Science

SKILLS: Python, Django, FastAPI, PostgreSQL, MongoDB, AWS, Docker, Git

CERTIFICATIONS: AWS Solutions Architect Associate
""",
    "Candidate_B": """
NAME: Priya Sharma
EXPERIENCE:
- Java Developer at Enterprise Corp (4 years) - Java Spring, Oracle DB
- Frontend Developer at DigitalAgency (2 years) - React, JavaScript, CSS

EDUCATION: B.Tech Information Technology

SKILLS: Java, Spring, React, JavaScript, Oracle Database, HTML/CSS

CERTIFICATIONS: Oracle Certified Associate Java Programmer
""",
    "Candidate_C": """
NAME: Aman Singh
EXPERIENCE:
- Senior Python Developer at CloudTech (6 years) - Python, Django, FastAPI, PostgreSQL, MongoDB
- DevOps Engineer at DataSystems (2 years) - AWS, Docker, Kubernetes, CI/CD
- Python Developer at InnovateLabs (3 years) - Django, REST APIs, TDD

EDUCATION: B.Tech Computer Science, M.Tech Data Science

SKILLS: Python, Django, FastAPI, PostgreSQL, MongoDB, AWS, GCP, Docker, Kubernetes, Microservices, Jenkins, GitLab CI, Leadership

CERTIFICATIONS: AWS Solutions Architect Professional, Kubernetes Administrator
PROJECTS: Built microservices platform, Mentored 3 junior developers
""",
    "Candidate_D": """
NAME: Zara Khan
EXPERIENCE:
- Python Developer at AIStartup (2 years) - Python, Machine Learning, TensorFlow
- Data Analyst at RetailCorp (1.5 years) - Python, Pandas, SQL, Analytics

EDUCATION: B.Tech Information Technology

SKILLS: Python, Machine Learning, TensorFlow, Pandas, SQL, Tableau, Excel

CERTIFICATIONS: Google Cloud Associate Cloud Engineer
"""
}


def screen_resume(jd: str, resume: str, candidate_name: str) -> dict:
    """
    Screen a single resume against a job description using Claude
    
    Args:
        jd: Job description text
        resume: Resume text
        candidate_name: Candidate identifier
        
    Returns:
        Dictionary with screening results
    """
    
    screening_prompt = f"""
You are an expert HR recruiter. Analyze this resume against the job description and provide a structured evaluation.

JOB DESCRIPTION:
{jd}

RESUME:
{resume}

Provide your analysis in the following JSON format (ONLY valid JSON, no markdown or extra text):
{{
    "match_score": <0-100 integer>,
    "strengths": [
        "<strength 1>",
        "<strength 2>",
        "<strength 3>"
    ],
    "gaps": [
        "<gap 1>",
        "<gap 2>",
        "<gap 3>"
    ],
    "recommendation": "<Strong Fit / Moderate Fit / Not Fit>",
    "reasoning": "<brief explanation of the decision>"
}}

Scoring Criteria:
- 80-100: Strong Fit (meets most/all requirements, excellent alignment)
- 60-79: Moderate Fit (meets some requirements, could grow into role)
- 40-59: Weak Fit (meets few requirements, significant gaps)
- 0-39: Not Fit (does not meet requirements)

Be fair but objective. Consider both stated and implied skills.
"""
    
    try:
        message = client.messages.create(
            model="claude-opus-4-20250805",
            max_tokens=1024,
            messages=[
                {"role": "user", "content": screening_prompt}
            ]
        )
        
        # Extract and parse the JSON response
        response_text = message.content[0].text
        
        # Clean up potential markdown formatting
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.startswith('```'):
            response_text = response_text[3:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
            
        result = json.loads(response_text.strip())
        result['candidate_name'] = candidate_name
        
        return result
        
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON for {candidate_name}: {e}")
        return {
            "candidate_name": candidate_name,
            "match_score": 0,
            "strengths": ["Unable to parse"],
            "gaps": ["Error in evaluation"],
            "recommendation": "Error",
            "reasoning": str(e)
        }
    except Exception as e:
        print(f"Error screening {candidate_name}: {e}")
        return {
            "candidate_name": candidate_name,
            "match_score": 0,
            "strengths": [],
            "gaps": [],
            "recommendation": "Error",
            "reasoning": f"API Error: {str(e)}"
        }


def screen_batch(jd: str, resumes: dict) -> list:
    """
    Screen multiple resumes and return ranked results
    
    Args:
        jd: Job description
        resumes: Dictionary of candidate names and resume texts
        
    Returns:
        List of screening results sorted by match score
    """
    results = []
    
    print(f"Screening {len(resumes)} resumes...\n")
    
    for candidate_name, resume_text in resumes.items():
        print(f"Evaluating {candidate_name}...")
        result = screen_resume(jd, resume_text, candidate_name)
        results.append(result)
        print(f"  Score: {result.get('match_score', 'N/A')}/100 - {result.get('recommendation', 'N/A')}\n")
    
    # Sort by match score (descending)
    results.sort(key=lambda x: x.get('match_score', 0), reverse=True)
    
    return results


def format_output(results: list) -> str:
    """Format results as readable text"""
    output = "=" * 80 + "\n"
    output += "AI RESUME SCREENING RESULTS\n"
    output += "=" * 80 + "\n\n"
    
    for i, result in enumerate(results, 1):
        output += f"{i}. {result['candidate_name']}\n"
        output += "-" * 40 + "\n"
        output += f"   Match Score: {result.get('match_score', 'N/A')}/100\n"
        output += f"   Recommendation: {result.get('recommendation', 'N/A')}\n"
        output += f"   Reasoning: {result.get('reasoning', 'N/A')}\n\n"
        
        strengths = result.get('strengths', [])
        output += "   Strengths:\n"
        for strength in strengths:
            output += f"   • {strength}\n"
        
        gaps = result.get('gaps', [])
        output += "   Gaps:\n"
        for gap in gaps:
            output += f"   • {gap}\n"
        
        output += "\n"
    
    return output


def export_to_json(results: list, filename: str = "screening_results.json"):
    """Export results to JSON file"""
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Results exported to {filename}")
    return filename


def main():
    """Main execution"""
    print("🚀 AI Resume Screening System")
    print("=" * 80 + "\n")
    
    # Run screening with sample data
    results = screen_batch(SAMPLE_JD, SAMPLE_RESUMES)
    
    # Display results
    formatted_output = format_output(results)
    print(formatted_output)
    
    # Export to JSON
    export_to_json(results)
    
    # Also save formatted output
    with open("screening_results.txt", 'w') as f:
        f.write(formatted_output)
    
    print("\n✅ Screening complete!")
    print("Files saved: screening_results.json, screening_results.txt")
    
    return results


if __name__ == "__main__":
    main()
