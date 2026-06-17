# 📄 Resume Insight &bull; Student Resume Optimizer

Resume Insight is an interactive, local web application designed to help students analyze and optimize their resumes as they transition from academic settings to technical roles. 

By uploading a PDF resume, students receive an instant, multi-dimensional audit of their technical skills, formatting details, career path alignment, and custom-tailored interview preparation.

---

## ✨ Core Features

* **PDF Content Extraction**: Extracts raw text blocks from uploaded PDF files safely and locally.
* **Resume Completeness Scoring**: Evaluates the resume out of 100 based on the presence of contact links, action verbs, skill densities, and quantitative metrics (such as percentages or financial numbers).
* **Track Classification**: Classifies candidate profiles into target career tracks:
  * *Software Engineering*
  * *Machine Learning Engineering*
  * *Web Development / Fullstack*
  * *Data Analysis / Science*
* **Skill Radar**: Identifies and groups technical keywords into Programming Languages, Databases, Web Development, Data Analytics, Machine Learning, and Tools.
* **Core Competency Audit**: Cross-references detected skills with critical requirements for the target career track to isolate missing skills.
* **Actionable Learning Roadmap**: Synthesizes a step-by-step roadmap to acquire missing skills, including suggested learning paths and educational resources.
* **Custom Interview Prep**: Generates specialized technical and behavioral questions derived directly from the candidate's skills and target track, complete with revealable answer tips.
* **Local History & Privacy**: Automatically purges raw PDF files immediately after extraction. Analysis reports are saved locally as lightweight JSON structures, allowing students to load or delete past results from a history sidebar.

---

## 🛠️ Technology Stack

* **Backend**: Python 3.11, Flask, pypdf, re (Regular Expressions)
* **Frontend**: Vanilla HTML5, CSS3 (translucent glassmorphic layout, SVG dials, flex/grid systems), ES6 JavaScript (XHR/AJAX uploads, dynamic DOM renders)
* **Design Systems**: Dark space theme loaded with Google Fonts (Plus Jakarta Sans) and FontAwesome icon assets.

---

## 📂 Directory Structure

```
resume-insight/
├── app.py                # Main Flask server and REST routing endpoints
├── analyzer.py           # Core text parser, keyword scanners, and roadmap logic
├── README.md             # Project documentation (this file)
├── requirements.txt      # Python package list (Flask, pypdf)
├── uploads/              # Temporary directory for file upload operations
├── data/                 # Local JSON database storage for analysis reports
├── templates/
│   └── index.html        # Tabbed dashboard GUI framework
└── static/
    ├── css/
    │   └── style.css     # Premium dark theme responsive styling
    └── js/
        └── app.js        # Frontend state controller and circular dial animator
```

---

## 🚀 Installation & Running Locally

### Prerequisites
Make sure you have Python 3.8+ installed on your system.

### Setup Instructions

1. Open your terminal and navigate to the project directory:
   ```powershell
   cd C:\Users\yanda\Documents\bq-release-notes\resume-insight
   ```

2. Create a virtual environment:
   ```powershell
   python -m venv .venv
   ```

3. Activate the virtual environment:
   * **Windows**:
     ```powershell
     .venv\Scripts\activate
     ```
   * **macOS/Linux**:
     ```bash
     source .venv/bin/activate
     ```

4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Run the Flask application:
   ```bash
   python app.py
   ```

6. Open your web browser and navigate to:
   👉 **`http://127.0.0.1:5001`**

---

## 🔌 API Documentation

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/` | `GET` | Serves the main single-page HTML dashboard. |
| `/api/upload` | `POST` | Uploads a PDF resume, parses its content, creates a JSON report, and purges the PDF. |
| `/api/history` | `GET` | Lists all saved JSON analysis reports (ID, candidate name, track, score, timestamp). |
| `/api/report/<report_id>` | `GET` | Retrieves the full structured JSON report matching `report_id`. |
| `/api/report/<report_id>` | `DELETE` | Deletes the saved JSON report matching `report_id` from local disk. |
