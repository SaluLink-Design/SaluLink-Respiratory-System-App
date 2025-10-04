#!/usr/bin/env python3
"""
Complete Workflow Test
Tests the entire SaluLink Specialist Aid Documentation App workflow
"""

import json
import os
from datetime import datetime
from authi_model import AuthiModel
from clinicalbert_service import ClinicalBERTService
from pdf_generator import PDFGenerator

def test_complete_workflow():
    """Test the complete workflow from note input to PDF generation"""
    print("🧪 Testing Complete SaluLink Specialist Aid Documentation App Workflow")
    print("=" * 70)
    
    # Initialize services
    print("\n1️⃣ Initializing Services...")
    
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
        
    except Exception as e:
        print(f"❌ Error initializing services: {e}")
        return False
    
    # Test clinical note analysis
    print("\n2️⃣ Testing Clinical Note Analysis...")
    
    test_note = """
    Patient presents with chronic cough and wheezing consistent with asthma. 
    History of recurrent respiratory infections. Spirometry shows airflow obstruction.
    Patient is a 45-year-old male with 20 pack-year smoking history.
    """
    
    try:
        detected_conditions = clinicalbert_service.extract_conditions(test_note)
        print(f"✅ Detected {len(detected_conditions)} conditions:")
        for condition in detected_conditions:
            print(f"   • {condition['condition']} (confidence: {condition['confidence']:.2f})")
    except Exception as e:
        print(f"❌ Error analyzing note: {e}")
        return False
    
    # Test condition confirmation
    print("\n3️⃣ Testing Condition Confirmation...")
    
    try:
        confirmed_conditions = []
        for condition in detected_conditions:
            if condition['confidence'] > 0.3:  # Threshold for confirmation
                condition_data = authi_model.query_condition(condition['condition'])
                if condition_data:
                    confirmed_conditions.append({
                        'name': condition_data['name'],
                        'icd_codes': condition_data['icd_codes'],
                        'descriptions': condition_data['descriptions'],
                        'diagnostic_basket': condition_data['diagnostic_basket'],
                        'ongoing_management_basket': condition_data['ongoing_management_basket']
                    })
                    print(f"✅ Confirmed: {condition_data['name']}")
        
        print(f"✅ Confirmed {len(confirmed_conditions)} conditions")
    except Exception as e:
        print(f"❌ Error confirming conditions: {e}")
        return False
    
    # Test treatment selection
    print("\n4️⃣ Testing Treatment Selection...")
    
    try:
        selected_treatments = []
        for condition in confirmed_conditions:
            # Select first diagnostic procedure
            if condition['diagnostic_basket']['procedures']:
                selected_treatments.append({
                    'basket_type': 'Diagnostic',
                    'procedures': [condition['diagnostic_basket']['procedures'][0]]
                })
                print(f"✅ Selected diagnostic procedure for {condition['name']}")
            
            # Select first ongoing management procedure
            if condition['ongoing_management_basket']['procedures']:
                selected_treatments.append({
                    'basket_type': 'Ongoing Management',
                    'procedures': [condition['ongoing_management_basket']['procedures'][0]]
                })
                print(f"✅ Selected ongoing management procedure for {condition['name']}")
        
        print(f"✅ Selected {len(selected_treatments)} treatment baskets")
    except Exception as e:
        print(f"❌ Error selecting treatments: {e}")
        return False
    
    # Test PDF generation
    print("\n5️⃣ Testing PDF Generation...")
    
    try:
        pdf_path = pdf_generator.generate_claim_pdf(
            original_note=test_note,
            confirmed_conditions=confirmed_conditions,
            selected_treatments=selected_treatments,
            evidence_files=[{
                'treatment_name': 'Flow volume test',
                'procedure_code': '1188 or 1186',
                'filename': 'test_spirometry.pdf',
                'upload_date': datetime.now().strftime('%Y-%m-%d')
            }]
        )
        
        if os.path.exists(pdf_path):
            file_size = os.path.getsize(pdf_path)
            print(f"✅ PDF generated successfully: {pdf_path}")
            print(f"   File size: {file_size:,} bytes")
        else:
            print(f"❌ PDF file not found: {pdf_path}")
            return False
            
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        return False
    
    # Test data export
    print("\n6️⃣ Testing Data Export...")
    
    try:
        export_data = {
            'test_timestamp': datetime.now().isoformat(),
            'original_note': test_note,
            'detected_conditions': detected_conditions,
            'confirmed_conditions': confirmed_conditions,
            'selected_treatments': selected_treatments,
            'pdf_path': pdf_path
        }
        
        export_filename = f"workflow_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(export_filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"✅ Test data exported to: {export_filename}")
        
    except Exception as e:
        print(f"❌ Error exporting data: {e}")
        return False
    
    # Summary
    print("\n🎉 WORKFLOW TEST COMPLETED SUCCESSFULLY!")
    print("=" * 70)
    print("✅ All components working correctly:")
    print("   • ClinicalBERT service - Condition extraction")
    print("   • Authi 1.0 engine - Condition confirmation & treatment mapping")
    print("   • PDF generator - PMB-compliant document creation")
    print("   • Data export - Complete workflow documentation")
    print("\n🚀 The SaluLink Specialist Aid Documentation App is ready for use!")
    
    return True

if __name__ == "__main__":
    success = test_complete_workflow()
    exit(0 if success else 1)
