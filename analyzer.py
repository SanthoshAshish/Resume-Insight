import re
import os
import uuid
from datetime import datetime
from pypdf import PdfReader

# --- VOCABULARY & DICTIONARIES ---
SKILL_CATEGORIES = {
    "Programming Languages": [
        "Python", "Java", "C\\+\\+", "C\\#", "JavaScript", "TypeScript", 
        "Ruby", "Go", "Rust", "PHP", "Swift", "Kotlin", "R", "SQL", 
        "MATLAB", "HTML", "CSS", "Scala", "Perl", "Julia"
    ],
    "Databases": [
        "PostgreSQL", "MySQL", "SQLite", "MongoDB", "Redis", "Cassandra", 
        "DynamoDB", "Oracle", "Firebase", "MariaDB", "Neo4j", "Elasticsearch",
        "SQLite3", "SQL Server", "MSSQL"
    ],
    "Web Development": [
        "React", "Angular", "Vue", "Node\\.js", "Django", "Flask", "Express", 
        "FastAPI", "Spring Boot", "ASP\\.NET", "Laravel", "Ruby on Rails", 
        "HTML5", "CSS3", "Tailwind", "Bootstrap", "GraphQL", "REST API",
        "WebSockets", "jQuery", "Redux", "Next\\.js", "Svelte"
    ],
    "Data Analytics": [
        "Pandas", "NumPy", "Tableau", "Power BI", "Excel", "Spark", "Hadoop", 
        "Hive", "SAS", "SPSS", "Matplotlib", "Seaborn", "ETL", "Data Warehousing",
        "Data Pipelines", "Looker", "BigQuery", "Snowflake", "Databricks"
    ],
    "Machine Learning": [
        "PyTorch", "TensorFlow", "Scikit-learn", "Keras", "OpenCV", "NLP", 
        "Deep Learning", "Computer Vision", "Hugging Face", "BERT", "CNN", 
        "RNN", "LLM", "Generative AI", "Natural Language Processing", 
        "Reinforcement Learning", "MLflow", "Scikit Learn"
    ],
    "Tools": [
        "Git", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Linux", 
        "Jenkins", "CI/CD", "Terraform", "Ansible", "Jira", "Confluence", 
        "GitHub", "GitLab", "Nginx", "Webpack", "Maven", "Gradle", "Heroku",
        "Firebase", "Netlify", "Vercel", "Bash", "Shell"
    ]
}

# Critical skills required for different career tracks
TRACK_CRITICAL_SKILLS = {
    "Machine Learning Engineer": ["Python", "PyTorch", "TensorFlow", "Scikit-learn", "Docker", "Git", "SQL"],
    "Web Developer / Fullstack Engineer": ["JavaScript", "HTML", "CSS", "React", "Node.js", "SQL", "Git"],
    "Data Analyst / Scientist": ["Python", "R", "SQL", "Pandas", "NumPy", "Tableau", "Excel"],
    "Software Engineer": ["Java", "Python", "C++", "C#", "Git", "SQL", "Docker"]
}

# Action verbs to detect active descriptions
ACTION_VERBS = [
    "designed", "developed", "implemented", "created", "led", "managed",
    "optimized", "improved", "increased", "decreased", "built", "engineered",
    "analyzed", "conducted", "facilitated", "supervised", "integrated", "automated"
]

def extract_text_from_pdf(pdf_path):
    """Extracts raw text from a PDF file using pypdf."""
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text
    except Exception as e:
        raise IOError(f"Error reading PDF file: {str(e)}")

def parse_contact_info(text):
    """Parses email, phone, and links (LinkedIn/GitHub) from text."""
    info = {
        "email": None,
        "phone": None,
        "github": None,
        "linkedin": None,
        "portfolio": None
    }
    
    # Email regex
    email_match = re.search(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
    if email_match:
        info["email"] = email_match.group(0)
        
    # Phone regex (matches standard formats)
    phone_match = re.search(r'(?:\+?\d{1,3}[ -]?)?\(?\d{3}\)?[ -]?\d{3}[ -]?\d{4}', text)
    if phone_match:
        info["phone"] = phone_match.group(0)
        
    # GitHub link
    github_match = re.search(r'(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_-]+', text, re.IGNORECASE)
    if github_match:
        info["github"] = github_match.group(0)
        
    # LinkedIn link
    linkedin_match = re.search(r'(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+', text, re.IGNORECASE)
    if linkedin_match:
        info["linkedin"] = linkedin_match.group(0)
        
    return info

def guess_candidate_name(text):
    """Heuristic to guess candidate name from the top lines of the resume."""
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if not lines:
        return "Candidate"
        
    # Standard check: The first line often contains the name.
    # Exclude common headers, emails, numbers, or long descriptions.
    for line in lines[:3]:
        # Clean lines from symbols
        cleaned = re.sub(r'[^a-zA-Z\s]', '', line).strip()
        words = cleaned.split()
        
        # Candidate names are usually 2 to 3 words, capitalized, and not long
        if 2 <= len(words) <= 3 and all(w[0].isupper() for w in words if w):
            return cleaned
            
    return "Candidate"

def detect_skills(text):
    """Detects and categorizes skills from the resume text."""
    detected = {}
    total_count = 0
    
    for category, keywords in SKILL_CATEGORIES.items():
        detected[category] = []
        for keyword in keywords:
            # Word boundary regex to avoid partial matches (e.g. 'R' in 'React')
            # Handle special characters like C++ and C#
            escaped = keyword
            pattern = rf'\b{escaped}\b'
            
            # Special case boundary checks
            if keyword in ["C++", "C\\+\\+"]:
                pattern = r'C\+\+'
            elif keyword in ["C#", "C\\#"]:
                pattern = r'C\#'
            elif keyword in ["R", "R"]:
                pattern = r'\bR\b'
            elif keyword in ["Go", "Go"]:
                pattern = r'\bGo\b'
                
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                # Add human readable version
                clean_name = keyword.replace("\\", "")
                if clean_name == "Scikit Learn":
                    clean_name = "Scikit-learn"
                if clean_name not in detected[category]:
                    detected[category].append(clean_name)
                    total_count += 1
                    
    return detected, total_count

def determine_track(skills_dict):
    """Determines the primary career track of the student based on skill densities."""
    scores = {
        "Machine Learning Engineer": len(skills_dict.get("Machine Learning", [])),
        "Web Developer / Fullstack Engineer": len(skills_dict.get("Web Development", [])),
        "Data Analyst / Scientist": len(skills_dict.get("Data Analytics", [])),
        "Software Engineer": len(skills_dict.get("Programming Languages", [])) + len(skills_dict.get("Tools", []))
    }
    
    # Determine maximum category
    best_track = max(scores, key=scores.get)
    # If no skills detected, default to Software Engineer
    if scores[best_track] == 0:
        return "Software Engineer"
    return best_track

def generate_summary(name, track, skills_dict):
    """Generates a brief summary statement for the candidate."""
    langs = skills_dict.get("Programming Languages", [])
    top_langs = ", ".join(langs[:3]) if langs else "programming"
    
    tools = skills_dict.get("Tools", [])
    top_tools = f" and tools like {', '.join(tools[:2])}" if tools else ""
    
    return f"{name} is an aspiring {track} with skills in {top_langs}{top_tools}. Their resume shows a focus on technical implementations and project development."

def evaluate_strengths_and_weaknesses(text, contact_info, skills_dict, track):
    """Analyzes resume parameters to highlight strengths and identify missing areas."""
    strengths = []
    weaknesses = []
    
    # 1. Contact Information Strengths/Weaknesses
    if contact_info["email"] and contact_info["phone"]:
        strengths.append("Standard contact details (email and phone number) are clearly listed.")
    else:
        weaknesses.append("Missing crucial contact info (ensure email and phone are clearly visible).")
        
    if contact_info["github"]:
        strengths.append("Includes an active link to GitHub, indicating project transparency.")
    else:
        weaknesses.append("No GitHub profile detected. Recruiters value viewing project repositories.")
        
    if contact_info["linkedin"]:
        strengths.append("LinkedIn profile is present, aiding professional networking.")
    else:
        weaknesses.append("Missing LinkedIn URL. A complete profile is highly recommended for students.")
        
    # 2. Section Checks & Action Verbs
    # Quantifiable metrics check (numbers + %)
    metrics_match = re.findall(r'\b\d+%\b|\$\d+|\b\d+\s+percent\b|\b(?:increased|decreased|saved|reduced|optimized|improved)\b.*?\b\d+\b', text, re.IGNORECASE)
    if len(metrics_match) >= 2:
        strengths.append("Quantitative achievements are listed (use of impact metrics and percentages).")
    else:
        weaknesses.append("Lack of quantitative results. Try to describe projects using metrics (e.g., 'improved query speed by 15%').")
        
    # Action verbs check
    found_verbs = [v for v in ACTION_VERBS if re.search(rf'\b{v}\b', text, re.IGNORECASE)]
    if len(found_verbs) >= 4:
        strengths.append("Uses strong, professional action verbs to describe accomplishments.")
    else:
        weaknesses.append("Descriptions could be stronger. Start bullet points with strong action verbs (e.g. 'Engineered', 'Optimized').")
        
    # 3. Track Specific Skill Checks
    critical_skills = TRACK_CRITICAL_SKILLS.get(track, [])
    flattened_skills = [s.lower() for sublist in skills_dict.values() for s in sublist]
    
    missing_critical = []
    for skill in critical_skills:
        if skill.lower() not in flattened_skills:
            missing_critical.append(skill)
            
    if not missing_critical:
        strengths.append(f"Demonstrates a complete set of core technical competencies for a {track}.")
    else:
        strengths.append(f"Demonstrates fundamental skills matching a {track} track.")
        for ms in missing_critical:
            weaknesses.append(f"Missing core track skill: '{ms}'. Highly recommended to add this to your skill list.")
            
    # Resume structure check (length heuristic)
    if len(text) < 600:
        weaknesses.append("Resume is extremely short. Expand descriptions, include academic projects, or list relevant coursework.")
    elif len(text) > 4000:
        weaknesses.append("Resume contains a high density of text. Ensure it is formatted cleanly and fits on a single page.")
        
    return strengths, weaknesses, missing_critical

def generate_roadmap(track, missing_skills):
    """Generates a learning roadmap tailored to the career track and missing skills."""
    roadmap = []
    
    # Fallback missing skills if none detected
    skills_to_learn = missing_skills if missing_skills else ["SQL", "Docker", "Cloud Basics"]
    
    if track == "Machine Learning Engineer":
        roadmap.append({
            "phase": "Phase 1: Foundations & Core Math",
            "action": "Ensure strong foundations in Linear Algebra, Statistics, and core Python libraries (NumPy, Pandas).",
            "resources": "MIT 18.06 Linear Algebra (OpenCourseWare), Python Data Science Handbook."
        })
        roadmap.append({
            "phase": "Phase 2: Core ML Frameworks",
            "action": f"Master libraries you need like {', '.join(skills_to_learn[:2])}. Build classification and regression pipelines.",
            "resources": "Kaggle Learn, Coursera Deep Learning Specialization."
        })
        roadmap.append({
            "phase": "Phase 3: Production & Deployment",
            "action": "Learn Docker containerization and deploy an ML model as a Flask/FastAPI backend on AWS or GCP.",
            "resources": "Docker for Beginners tutorial, AWS SageMaker documentation."
        })
    elif track == "Web Developer / Fullstack Engineer":
        roadmap.append({
            "phase": "Phase 1: Advanced Javascript & Styling",
            "action": "Deep dive into ES6+, async programming, and modern styling libraries (Tailwind CSS, Bootstrap).",
            "resources": "MDN JavaScript guide, JavaScript Info."
        })
        roadmap.append({
            "phase": "Phase 2: Frontend & Backend Frameworks",
            "action": f"Practice building web applications using modern stacks. Focus on {', '.join(skills_to_learn[:2])}.",
            "resources": "Full Stack Open (University of Helsinki), Odin Project."
        })
        roadmap.append({
            "phase": "Phase 3: DB Integration & Hosting",
            "action": "Integrate relational databases (MySQL/PostgreSQL) and host applications on cloud services.",
            "resources": "FreeCodeCamp Back End Development certification, Heroku/Vercel deployment guides."
        })
    elif track == "Data Analyst / Scientist":
        roadmap.append({
            "phase": "Phase 1: SQL & Data Extraction",
            "action": "Learn advanced SQL queries, joins, window functions, and database schema layouts.",
            "resources": "SQLZoo, Hackerrank SQL practice tracks."
        })
        roadmap.append({
            "phase": "Phase 2: Analytics & Visualization Tools",
            "action": f"Leverage Python tools (Pandas) and visualization software like {', '.join(skills_to_learn[:2])} for storytelling.",
            "resources": "Google Data Analytics Professional Certificate, Storytelling with Data."
        })
        roadmap.append({
            "phase": "Phase 3: Advanced Stats & Case Studies",
            "action": "Run hypothesis tests, A/B testing configurations, and build clean interactive dashboards.",
            "resources": "Introduction to Statistical Learning, Tableau Public dashboards."
        })
    else:  # Software Engineer
        roadmap.append({
            "phase": "Phase 1: Data Structures & Algorithms",
            "action": "Solve computational problems focusing on Big-O notation, trees, graphs, and dynamic programming.",
            "resources": "LeetCode, NeetCode, Cracking the Coding Interview."
        })
        roadmap.append({
            "phase": "Phase 2: OOP & System Design",
            "action": f"Create object-oriented applications. Incorporate version control ({', '.join(skills_to_learn[:2])}).",
            "resources": "Grokking the System Design Interview, Head First Design Patterns."
        })
        roadmap.append({
            "phase": "Phase 3: Automation & CI/CD Pipelines",
            "action": "Learn to containerize deployments and construct automated testing sequences (GitLab CI / Jenkins).",
            "resources": "GitHub Actions documentation, Linux Command Line tutorial."
        })
        
    return roadmap

def generate_interview_questions(skills_dict, track, text):
    """Generates technical and behavioral interview questions based on the candidate profile."""
    questions = []
    
    # 1. Behavioral Question (Always relevant)
    questions.append({
        "type": "Behavioral",
        "question": "Describe a technical project listed on your resume. What was the biggest challenge you faced, and how did you resolve it?",
        "tip": "Use the STAR method (Situation, Task, Action, Result) to format your response, emphasizing your individual actions."
    })
    
    # 2. Track Specific Question
    if track == "Machine Learning Engineer":
        questions.append({
            "type": "Technical (ML Engineering)",
            "question": "How do you detect overfitting in a machine learning model, and what strategies would you use to prevent it?",
            "tip": "Discuss validation curves, regularization (L1/L2), dropout layers in neural networks, and increasing data diversity."
        })
    elif track == "Web Developer / Fullstack Engineer":
        questions.append({
            "type": "Technical (Web Architecture)",
            "question": "What is the difference between client-side rendering (CSR) and server-side rendering (SSR), and when would you choose one over the other?",
            "tip": "Discuss initial load times, SEO benefits, and dynamic client routing mechanisms."
        })
    elif track == "Data Analyst / Scientist":
        questions.append({
            "type": "Technical (Data Analysis)",
            "question": "What are window functions in SQL, and how do they differ from simple GROUP BY clauses?",
            "tip": "Explain that window functions perform calculations across rows related to the current row without collapsing them into a single output row."
        })
    else:
        questions.append({
            "type": "Technical (Software Engineering)",
            "question": "Can you explain the differences between relational (SQL) and non-relational (NoSQL) databases, and when you would select each?",
            "tip": "Compare ACID guarantees, relational joins, structured schemas, horizontal scaling, and document store styles."
        })
        
    # 3. Specific Skill Questions (Select up to 2 detected skills)
    all_skills = [s for sublist in skills_dict.values() for s in sublist]
    
    skill_questions = {
        "Python": {
            "type": "Technical (Python)",
            "question": "Explain the difference between deep copy and shallow copy in Python, and how they apply to list structures.",
            "tip": "Mention the 'copy' module. Shallow copy creates a new compound object but references elements of the original, while deep copy recursively duplicates elements."
        },
        "Java": {
            "type": "Technical (Java)",
            "question": "What is the difference between Interface and Abstract Class in Java, and when would you use each?",
            "tip": "Discuss multi-inheritance support, member access levels, and abstract methods."
        },
        "PyTorch": {
            "type": "Technical (PyTorch)",
            "question": "Explain the role of 'autograd' and the 'backward()' function in PyTorch.",
            "tip": "Describe dynamic computation graphs, tensor leaf nodes, parameter tracking, and gradient calculation during backpropagation."
        },
        "Docker": {
            "type": "Technical (Docker)",
            "question": "What is the difference between a Docker image and a Docker container?",
            "tip": "An image is a read-only template with instructions for creating a container; a container is a runnable instance of an image."
        },
        "SQL": {
            "type": "Technical (SQL)",
            "question": "What is database normalization, and why is it important?",
            "tip": "Discuss minimizing redundancy, tabular dependencies, standard normal forms (1NF, 2NF, 3NF), and maintaining data consistency."
        },
        "React": {
            "type": "Technical (React)",
            "question": "Explain React's Virtual DOM and how the reconciliation process works.",
            "tip": "React renders elements to a virtual tree, computes the diff against the previous version, and bats updates to update only modified nodes in the real DOM."
        },
        "Git": {
            "type": "Technical (Git)",
            "question": "What is the difference between git merge and git rebase?",
            "tip": "Merge preserves absolute history branch timelines, whereas rebase shifts the entire branch base to simplify commit histories."
        }
    }
    
    added_skills = 0
    for skill in all_skills:
        if skill in skill_questions and added_skills < 2:
            questions.append(skill_questions[skill])
            added_skills += 1
            
    # Fallback to general programming if no matching skills found
    if added_skills == 0:
        questions.append({
            "type": "Technical (Coding)",
            "question": "What is the computational complexity (time and space) of finding an element in a sorted list using binary search?",
            "tip": "Discuss logarithmic search ranges: Time Complexity is O(log n), Space Complexity is O(1) for iterative implementations."
        })
        
    return questions

def calculate_score(contact_info, total_skills, strengths, weaknesses):
    """Computes a resume completeness score out of 100 based on parsed fields."""
    score = 40  # Base score for an uploaded readable file
    
    # Links & contacts (Max +20)
    if contact_info["email"]: score += 5
    if contact_info["phone"]: score += 5
    if contact_info["github"]: score += 5
    if contact_info["linkedin"]: score += 5
    
    # Skills density (Max +20)
    if total_skills >= 12:
        score += 20
    elif total_skills >= 8:
        score += 15
    elif total_skills >= 4:
        score += 10
    else:
        score += 5
        
    # Strengths density (Max +20)
    strength_count = len(strengths)
    if strength_count >= 5:
        score += 20
    elif strength_count >= 3:
        score += 15
    else:
        score += 10
        
    # Adjust score based on severe weaknesses (caps score)
    penalties = 0
    for w in weaknesses:
        if "Missing crucial contact" in w:
            penalties += 8
        if "extremely short" in w:
            penalties += 15
            
    score = max(20, min(100, score - penalties))
    return int(score)

def analyze_resume(pdf_path, filename):
    """Performs the complete end-to-end analysis of a PDF resume."""
    # 1. Extract text
    raw_text = extract_text_from_pdf(pdf_path)
    
    # 2. Extract key details
    contact_info = parse_contact_info(raw_text)
    name = guess_candidate_name(raw_text)
    
    # 3. Detect skills
    skills_dict, total_skills = detect_skills(raw_text)
    
    # 4. Determine track
    track = determine_track(skills_dict)
    
    # 5. Generate summary
    summary = generate_summary(name, track, skills_dict)
    
    # 6. Evaluate strengths and weaknesses
    strengths, weaknesses, missing_skills = evaluate_strengths_and_weaknesses(
        raw_text, contact_info, skills_dict, track
    )
    
    # 7. Generate score
    score = calculate_score(contact_info, total_skills, strengths, weaknesses)
    
    # 8. Generate learning roadmap
    roadmap = generate_roadmap(track, missing_skills)
    
    # 9. Generate interview questions
    interview_questions = generate_interview_questions(skills_dict, track, raw_text)
    
    # 10. Assemble and return report
    report = {
        "id": str(uuid.uuid4()),
        "filename": filename,
        "analyzed_at": datetime.utcnow().isoformat() + "Z",
        "personal_info": {
            "name": name,
            "email": contact_info["email"],
            "phone": contact_info["phone"],
            "github": contact_info["github"],
            "linkedin": contact_info["linkedin"]
        },
        "score": score,
        "career_track": track,
        "summary": summary,
        "skills": skills_dict,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "roadmap": roadmap,
        "interview_questions": interview_questions
    }
    
    return report
