#!/usr/bin/env python3
"""
SaluLink Specialist Aid Documentation App
Main Flask application for PMB-compliant respiratory condition documentation
"""

from flask import Flask, render_template, request, jsonify, send_file
import json
import os
import tempfile
from datetime import datetime
from werkzeug.utils import secure_filename
import uuid

# Import our custom modules
from authi_model import AuthiModel
from clinicalbert_service import ClinicalBERTService
from pdf_generator import PDFGenerator

app = Flask(__name__)
app.config['SECRET_KEY'] = 'salulink-respiratory-system-2024'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Allowed file extensions for evidence uploads
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'txt'}

# Initialize services
authi_model = None
clinicalbert_service = None
pdf_generator = None

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def initialize_services():
    """Initialize all required services"""
    global authi_model, clinicalbert_service, pdf_generator
    
    try:
        # Initialize Authi 1.0
        authi_model = AuthiModel()
        authi_model.load_data(
            "Respiratory System Condtions.csv", 
            "Respiratory System Treatment.csv .csv"
        )
        print("✅ Authi 1.0 initialized successfully")
        
        # Initialize ClinicalBERT service
        clinicalbert_service = ClinicalBERTService()
        print("✅ ClinicalBERT service initialized successfully")
        
        # Initialize PDF generator
        pdf_generator = PDFGenerator()
        print("✅ PDF generator initialized successfully")
        
        return True
    except Exception as e:
        print(f"❌ Error initializing services: {e}")
        return False

@app.route('/')
def index():
    """Main application page"""
    return render_template('index.html')

@app.route('/api/analyze_note', methods=['POST'])
def analyze_note():
    """Analyze clinical note using ClinicalBERT"""
    try:
        data = request.get_json()
        clinical_note = data.get('note', '').strip()
        
        if not clinical_note:
            return jsonify({'error': 'No clinical note provided'}), 400
        
        # Use ClinicalBERT to extract conditions
        detected_conditions = clinicalbert_service.extract_conditions(clinical_note)
        
        return jsonify({
            'success': True,
            'detected_conditions': detected_conditions,
            'original_note': clinical_note
        })
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/api/get_condition_details', methods=['POST'])
def get_condition_details():
    """Get detailed condition information from Authi 1.0"""
    try:
        data = request.get_json()
        condition_name = data.get('condition_name', '').strip()
        
        if not condition_name:
            return jsonify({'error': 'No condition name provided'}), 400
        
        # Query Authi 1.0 for condition details
        condition_data = authi_model.query_condition(condition_name)
        
        if not condition_data:
            return jsonify({'error': f'Condition "{condition_name}" not found'}), 404
        
        return jsonify({
            'success': True,
            'condition_data': condition_data
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to get condition details: {str(e)}'}), 500

@app.route('/api/upload_evidence', methods=['POST'])
def upload_evidence():
    """Upload evidence files for treatments"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        treatment_id = request.form.get('treatment_id')
        procedure_code = request.form.get('procedure_code')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not treatment_id or not procedure_code:
            return jsonify({'error': 'Missing treatment information'}), 400
        
        if file and allowed_file(file.filename):
            # Create upload directory if it doesn't exist
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            
            # Generate unique filename
            filename = secure_filename(file.filename)
            file_extension = filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{treatment_id}_{procedure_code}_{uuid.uuid4().hex}.{file_extension}"
            
            # Save file
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(file_path)
            
            return jsonify({
                'success': True,
                'file_path': file_path,
                'filename': unique_filename,
                'treatment_id': treatment_id,
                'procedure_code': procedure_code
            })
        
        return jsonify({'error': 'Invalid file type'}), 400
        
    except Exception as e:
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500

@app.route('/api/generate_pdf', methods=['POST'])
def generate_pdf():
    """Generate PDF claim document"""
    try:
        data = request.get_json()
        
        # Validate required data
        required_fields = ['original_note', 'confirmed_conditions', 'selected_treatments']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Generate PDF
        pdf_path = pdf_generator.generate_claim_pdf(
            original_note=data['original_note'],
            confirmed_conditions=data['confirmed_conditions'],
            selected_treatments=data['selected_treatments'],
            evidence_files=data.get('evidence_files', [])
        )
        
        return jsonify({
            'success': True,
            'pdf_path': pdf_path,
            'download_url': f'/download_pdf/{os.path.basename(pdf_path)}'
        })
        
    except Exception as e:
        return jsonify({'error': f'PDF generation failed: {str(e)}'}), 500

@app.route('/download_pdf/<filename>')
def download_pdf(filename):
    """Download generated PDF file"""
    try:
        pdf_path = os.path.join('generated_pdfs', filename)
        if os.path.exists(pdf_path):
            return send_file(pdf_path, as_attachment=True, download_name=f'PMB_Claim_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf')
        else:
            return jsonify({'error': 'PDF file not found'}), 404
    except Exception as e:
        return jsonify({'error': f'Download failed: {str(e)}'}), 500

@app.route('/api/get_available_conditions')
def get_available_conditions():
    """Get list of all available conditions"""
    try:
        conditions = authi_model.list_conditions()
        return jsonify({
            'success': True,
            'conditions': conditions
        })
    except Exception as e:
        return jsonify({'error': f'Failed to get conditions: {str(e)}'}), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    services_status = {
        'authi_model': authi_model is not None,
        'clinicalbert_service': clinicalbert_service is not None,
        'pdf_generator': pdf_generator is not None
    }
    
    all_healthy = all(services_status.values())
    
    return jsonify({
        'status': 'healthy' if all_healthy else 'unhealthy',
        'services': services_status,
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    # Initialize services on startup
    if initialize_services():
        print("🚀 Starting SaluLink Specialist Aid Documentation App...")
        app.run(debug=True, host='0.0.0.0', port=5000)
    else:
        print("❌ Failed to initialize services. Exiting.")
        exit(1)
