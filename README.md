# SaluLink Specialist Aid Documentation App

A comprehensive web application designed to assist medical specialists and their assistant teams in accurately documenting respiratory system cases for Prescribed Minimum Benefit (PMB) compliance.

## 🏥 Overview

The SaluLink Specialist Aid Documentation App integrates free-text clinical note analysis, condition detection, ICD-10 code mapping, and PMB treatment basket mapping. The system uses ClinicalBERT for note analysis and Authi 1.0 for compliance guidance, supported by two core datasets:

- **Respiratory System Conditions.csv** - Maps conditions to ICD-10 codes
- **Respiratory System Treatment.csv** - Maps conditions to diagnostic and management baskets

## 🚀 Features

### Core Functionality

- **Clinical Note Analysis**: Extract respiratory conditions from free-text notes using ClinicalBERT
- **Condition Detection**: Automatically identify Asthma, Bronchiectasis, and COPD
- **ICD-10 Mapping**: Map detected conditions to appropriate ICD-10 codes
- **PMB Compliance**: Generate treatment baskets for diagnostic and ongoing management
- **Evidence Upload**: Support for multiple file formats (PNG, JPG, PDF, DOC, DOCX, TXT)
- **PDF Export**: Generate PMB-compliant claim documents

### Supported Conditions

1. **Asthma** (J45.0, J45.1, J45.8, J45.9, J46)
2. **Bronchiectasis** (J47, Q33.4)
3. **Chronic Obstructive Pulmonary Disease** (J43.0-J43.9, J44.0-J44.9)

## 🛠️ Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone or download the project**

   ```bash
   cd "SaluLink Respiratory System App"
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Verify data files are present**
   - `Respiratory System Condtions.csv`
   - `Respiratory System Treatment.csv .csv`

4. **Run the application**

   ```bash
   python app.py
   ```

5. **Access the application**
   Open your browser and navigate to: `http://localhost:5000`

## 📋 Usage Workflow

### Step 1: Clinical Note Input

- Paste or type clinical notes in the text area
- Click "Analyze Note" to process the text

### Step 2: Condition Detection

- Review detected respiratory conditions
- Select relevant conditions with confidence scores
- Confirm selected conditions

### Step 3: ICD-10 Code Selection

- Choose appropriate ICD-10 codes for each condition
- Review code descriptions
- Confirm selected codes

### Step 4: Treatment Selection

- Select procedures from diagnostic and ongoing management baskets
- Review coverage limits and specialist coverage
- Confirm selected treatments

### Step 5: Evidence Upload

- Upload supporting documents for each treatment
- Drag and drop or browse for files
- Confirm evidence uploads

### Step 6: PDF Generation

- Review all information
- Generate PMB-compliant claim document
- Download the final PDF

## 🏗️ Architecture

### Core Components

#### 1. **Authi 1.0** (`authi_model.py`)

- Condition-to-treatment mapping engine
- ICD-10 code integration
- PMB compliance validation
- Data export capabilities

#### 2. **ClinicalBERT Service** (`clinicalbert_service.py`)

- Clinical note analysis using BERT
- Pattern matching for condition extraction
- Confidence scoring
- Fuzzy matching capabilities

#### 3. **PDF Generator** (`pdf_generator.py`)

- PMB-compliant document generation
- Professional formatting
- Evidence integration
- ReportLab-based PDF creation

#### 4. **Web Application** (`app.py`)

- Flask-based REST API
- File upload handling
- Session management
- Error handling

### Data Structure

#### Conditions Data (`Respiratory System Condtions.csv`)

```csv
CHRONIC CONDITIONS,ICD10 Code,ICD10 Description
Asthma,J45.0,Predominantly allergic asthma
Asthma,J45.1,Nonallergic asthma
...
```

#### Treatment Data (`Respiratory System Treatment.csv .csv`)

```csv
CONDITION,DIAGNOSTIC BASKET,DIAGNOSTIC BASKET,DIAGNOSTIC BASKET,ONGOING MANAGEMENT BASKET,ONGOING MANAGEMENT BASKET,ONGOING MANAGEMENT BASKET,ONGOING MANAGEMENT BASKET
CONDITION,PROCEDURE OR TEST DESCRIPTION,PROCEDURE OR TEST CODE,NUMBER OF PROCEDURES OR TESTS WE COVER,PROCEDURE OR TEST DESCRIPTION,PROCEDURE OR TEST CODE,NUMBER OF PROCEDURES OR TESTS WE COVER,NUMBER OF SPECIALISTS WE COVER EACH YEAR
Asthma,Flow volume test,"1188 or 1186",1,Flow volume test,"1188 or 1186",2,2
...
```

## 🔧 API Endpoints

### Core Endpoints

- `POST /api/analyze_note` - Analyze clinical notes
- `POST /api/get_condition_details` - Get condition information
- `POST /api/upload_evidence` - Upload evidence files
- `POST /api/generate_pdf` - Generate PDF claim
- `GET /api/get_available_conditions` - List all conditions
- `GET /api/health` - Health check

### Example API Usage

#### Analyze Clinical Note

```bash
curl -X POST http://localhost:5000/api/analyze_note \
  -H "Content-Type: application/json" \
  -d '{"note": "Patient presents with chronic cough and wheezing consistent with asthma."}'
```

#### Get Condition Details

```bash
curl -X POST http://localhost:5000/api/get_condition_details \
  -H "Content-Type: application/json" \
  -d '{"condition_name": "Asthma"}'
```

## 🧪 Testing

### Test ClinicalBERT Service

```bash
python clinicalbert_service.py
```

### Test Authi 1.0 CLI

```bash
python authi_cli.py
```

### Test PDF Generator

```bash
python pdf_generator.py
```

### Run Demo

```bash
python demo.py
```

## 📁 Project Structure

```
SaluLink Respiratory System App/
├── app.py                          # Main Flask application
├── authi_model.py                   # Authi 1.0 core engine
├── authi_cli.py                     # Command-line interface
├── clinicalbert_service.py          # ClinicalBERT service
├── pdf_generator.py                 # PDF generation service
├── demo.py                          # Demo script
├── requirements.txt                 # Python dependencies
├── templates/
│   └── index.html                   # Web interface
├── uploads/                         # Evidence file uploads
├── generated_pdfs/                  # Generated PDF files
├── Respiratory System Condtions.csv # Conditions data
├── Respiratory System Treatment.csv .csv # Treatment data
├── authi_export.json               # Exported Authi data
└── demo_export.json                # Demo export data
```

## 🔒 Security Considerations

- File upload validation and sanitization
- Secure filename generation
- Input validation and sanitization
- Error handling without information leakage

## 🚀 Deployment

### Production Deployment

1. **Install production dependencies**

   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn**

   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

3. **Configure reverse proxy** (nginx recommended)
4. **Set up SSL certificates**
5. **Configure environment variables**

### Docker Deployment

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

- Check the FAQ section in the application
- Review the API documentation
- Contact the development team

## 🔄 Version History

### Version 1.0.0

- Initial release
- Core PMB compliance functionality
- ClinicalBERT integration
- Authi 1.0 engine
- PDF generation
- Web interface

## 🎯 Future Enhancements

- Additional respiratory conditions
- Enhanced machine learning models
- Mobile application
- Integration with medical record systems
- Advanced reporting features
- Multi-language support

---

**SaluLink Specialist Aid Documentation App** - Streamlining PMB compliance for respiratory conditions.
