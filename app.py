import os
import json
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from analyzer import analyze_resume

app = Flask(__name__)

# --- CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
DATA_FOLDER = os.path.join(BASE_DIR, 'data')
ALLOWED_EXTENSIONS = {'pdf'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['DATA_FOLDER'] = DATA_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload size

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DATA_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- WEB ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

# --- API ROUTES ---
@app.route('/api/upload', methods=['POST'])
def upload_resume():
    if 'file' not in request.files:
        return jsonify({"status": "error", "message": "No file part in the request"}), 400
        
    file = request.files['file']
    if file.filename == '':
        return jsonify({"status": "error", "message": "No selected file"}), 400
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        try:
            # Save file temporarily
            file.save(temp_path)
            
            # Analyze
            report = analyze_resume(temp_path, filename)
            
            # Save report JSON
            report_id = report["id"]
            report_path = os.path.join(app.config['DATA_FOLDER'], f"{report_id}.json")
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=4, ensure_ascii=False)
                
            return jsonify({
                "status": "success",
                "message": "Resume analyzed successfully",
                "data": report
            })
            
        except Exception as e:
            return jsonify({"status": "error", "message": f"Error parsing resume: {str(e)}"}), 500
            
        finally:
            # Clean up uploaded PDF file to maintain privacy
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass
    else:
        return jsonify({"status": "error", "message": "Invalid file format. Please upload a PDF file."}), 400

@app.route('/api/history', methods=['GET'])
def get_history():
    history = []
    try:
        if os.path.exists(app.config['DATA_FOLDER']):
            for file_name in os.listdir(app.config['DATA_FOLDER']):
                if file_name.endswith('.json'):
                    file_path = os.path.join(app.config['DATA_FOLDER'], file_name)
                    with open(file_path, 'r', encoding='utf-8') as f:
                        report = json.load(f)
                        # Extract only high-level metadata for list performance
                        history.append({
                            "id": report.get("id"),
                            "filename": report.get("filename"),
                            "name": report.get("personal_info", {}).get("name", "Candidate"),
                            "score": report.get("score"),
                            "career_track": report.get("career_track"),
                            "analyzed_at": report.get("analyzed_at")
                        })
                        
        # Sort history by date analyzed (newest first)
        history.sort(key=lambda x: x.get("analyzed_at", ""), reverse=True)
        return jsonify({"status": "success", "data": history})
        
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to retrieve history: {str(e)}"}), 500

@app.route('/api/report/<report_id>', methods=['GET'])
def get_report(report_id):
    report_path = os.path.join(app.config['DATA_FOLDER'], f"{secure_filename(report_id)}.json")
    if not os.path.exists(report_path):
        return jsonify({"status": "error", "message": "Report not found"}), 404
        
    try:
        with open(report_path, 'r', encoding='utf-8') as f:
            report = json.load(f)
        return jsonify({"status": "success", "data": report})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to read report: {str(e)}"}), 500

@app.route('/api/report/<report_id>', methods=['DELETE'])
def delete_report(report_id):
    report_path = os.path.join(app.config['DATA_FOLDER'], f"{secure_filename(report_id)}.json")
    if not os.path.exists(report_path):
        return jsonify({"status": "error", "message": "Report not found"}), 404
        
    try:
        os.remove(report_path)
        return jsonify({"status": "success", "message": "Report deleted successfully"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Failed to delete report: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
