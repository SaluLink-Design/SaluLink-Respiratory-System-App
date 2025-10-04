#!/usr/bin/env python3
"""
PDF Generator
Generates PMB-compliant claim documents in PDF format
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import os
from datetime import datetime
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFGenerator:
    """
    Generates PMB-compliant claim documents in PDF format
    """
    
    def __init__(self):
        """Initialize the PDF generator"""
        self.output_dir = 'generated_pdfs'
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Define styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        
        logger.info("PDF Generator initialized")
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.darkblue,
            borderWidth=1,
            borderColor=colors.grey,
            borderPadding=5
        ))
        
        # Condition name style
        self.styles.add(ParagraphStyle(
            name='ConditionName',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceAfter=8,
            textColor=colors.darkgreen
        ))
        
        # Procedure style
        self.styles.add(ParagraphStyle(
            name='Procedure',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=4,
            leftIndent=20
        ))
        
        # Code style
        self.styles.add(ParagraphStyle(
            name='CustomCode',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.darkred,
            fontName='Courier'
        ))
    
    def generate_claim_pdf(self, 
                          original_note: str,
                          confirmed_conditions: List[Dict],
                          selected_treatments: List[Dict],
                          evidence_files: List[Dict] = None) -> str:
        """
        Generate a complete PMB claim PDF
        
        Args:
            original_note: Original clinical note
            confirmed_conditions: List of confirmed conditions with ICD codes
            selected_treatments: List of selected treatments
            evidence_files: List of uploaded evidence files
            
        Returns:
            Path to generated PDF file
        """
        try:
            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"PMB_Claim_{timestamp}.pdf"
            filepath = os.path.join(self.output_dir, filename)
            
            # Create PDF document
            doc = SimpleDocTemplate(filepath, pagesize=A4)
            story = []
            
            # Add header
            story.extend(self._add_header())
            
            # Add original note
            story.extend(self._add_original_note(original_note))
            
            # Add confirmed conditions
            story.extend(self._add_confirmed_conditions(confirmed_conditions))
            
            # Add selected treatments
            story.extend(self._add_selected_treatments(selected_treatments))
            
            # Add evidence files
            if evidence_files:
                story.extend(self._add_evidence_files(evidence_files))
            
            # Add footer
            story.extend(self._add_footer())
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"PDF generated successfully: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error generating PDF: {e}")
            raise
    
    def _add_header(self) -> List:
        """Add document header"""
        elements = []
        
        # Title
        title = Paragraph("SaluLink Specialist Aid Documentation", self.styles['CustomTitle'])
        elements.append(title)
        
        # Subtitle
        subtitle = Paragraph("PMB-Compliant Respiratory Condition Claim", self.styles['Heading2'])
        elements.append(subtitle)
        
        # Date and time
        timestamp = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        date_text = Paragraph(f"Generated on: {timestamp}", self.styles['Normal'])
        elements.append(date_text)
        
        elements.append(Spacer(1, 20))
        return elements
    
    def _add_original_note(self, note: str) -> List:
        """Add original clinical note section"""
        elements = []
        
        # Section header
        header = Paragraph("Original Clinical Note", self.styles['SectionHeader'])
        elements.append(header)
        
        # Note content
        note_para = Paragraph(note, self.styles['Normal'])
        elements.append(note_para)
        
        elements.append(Spacer(1, 20))
        return elements
    
    def _add_confirmed_conditions(self, conditions: List[Dict]) -> List:
        """Add confirmed conditions section"""
        elements = []
        
        # Section header
        header = Paragraph("Confirmed Conditions & ICD-10 Codes", self.styles['SectionHeader'])
        elements.append(header)
        
        for condition in conditions:
            # Condition name
            condition_name = Paragraph(condition['name'], self.styles['ConditionName'])
            elements.append(condition_name)
            
            # ICD codes table
            icd_data = [['ICD-10 Code', 'Description']]
            for code, desc in zip(condition['icd_codes'], condition['descriptions']):
                icd_data.append([code, desc])
            
            icd_table = Table(icd_data, colWidths=[1.5*inch, 4*inch])
            icd_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(icd_table)
            elements.append(Spacer(1, 15))
        
        return elements
    
    def _add_selected_treatments(self, treatments: List[Dict]) -> List:
        """Add selected treatments section"""
        elements = []
        
        # Section header
        header = Paragraph("Selected Treatments & Procedures", self.styles['SectionHeader'])
        elements.append(header)
        
        for treatment in treatments:
            # Treatment basket type
            basket_type = treatment['basket_type']
            basket_header = Paragraph(f"{basket_type} Basket", self.styles['ConditionName'])
            elements.append(basket_header)
            
            # Procedures table
            proc_data = [['Procedure', 'Code', 'Coverage', 'Specialist Coverage']]
            for procedure in treatment['procedures']:
                specialist_cov = str(procedure.get('specialist_coverage', 'N/A'))
                proc_data.append([
                    procedure['description'],
                    procedure['code'],
                    str(procedure['coverage_count']),
                    specialist_cov
                ])
            
            proc_table = Table(proc_data, colWidths=[2.5*inch, 1.5*inch, 1*inch, 1*inch])
            proc_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(proc_table)
            elements.append(Spacer(1, 15))
        
        return elements
    
    def _add_evidence_files(self, evidence_files: List[Dict]) -> List:
        """Add evidence files section"""
        elements = []
        
        # Section header
        header = Paragraph("Supporting Evidence Files", self.styles['SectionHeader'])
        elements.append(header)
        
        if not evidence_files:
            no_evidence = Paragraph("No evidence files uploaded.", self.styles['Normal'])
            elements.append(no_evidence)
        else:
            # Evidence table
            evidence_data = [['Treatment', 'Procedure Code', 'File Name', 'Upload Date']]
            for evidence in evidence_files:
                evidence_data.append([
                    evidence.get('treatment_name', 'N/A'),
                    evidence.get('procedure_code', 'N/A'),
                    evidence.get('filename', 'N/A'),
                    evidence.get('upload_date', 'N/A')
                ])
            
            evidence_table = Table(evidence_data, colWidths=[2*inch, 1.5*inch, 2*inch, 1.5*inch])
            evidence_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(evidence_table)
        
        elements.append(Spacer(1, 20))
        return elements
    
    def _add_footer(self) -> List:
        """Add document footer"""
        elements = []
        
        # Disclaimer
        disclaimer = Paragraph(
            "This document was generated by SaluLink Specialist Aid Documentation App. "
            "Please review all information before submission to medical schemes.",
            self.styles['Normal']
        )
        elements.append(disclaimer)
        
        elements.append(Spacer(1, 20))
        
        # Footer text
        footer = Paragraph(
            "SaluLink Respiratory System App - PMB Compliance Tool",
            self.styles['Normal']
        )
        elements.append(footer)
        
        return elements

# Example usage and testing
if __name__ == "__main__":
    # Test the PDF generator
    generator = PDFGenerator()
    
    # Sample data
    sample_note = "Patient presents with chronic cough and wheezing consistent with asthma. History of recurrent respiratory infections."
    
    sample_conditions = [{
        'name': 'Asthma',
        'icd_codes': ['J45.0', 'J45.1'],
        'descriptions': ['Predominantly allergic asthma', 'Nonallergic asthma']
    }]
    
    sample_treatments = [{
        'basket_type': 'Diagnostic',
        'procedures': [
            {
                'description': 'Flow volume test',
                'code': '1188 or 1186',
                'coverage_count': 1,
                'specialist_coverage': None
            }
        ]
    }]
    
    try:
        pdf_path = generator.generate_claim_pdf(
            original_note=sample_note,
            confirmed_conditions=sample_conditions,
            selected_treatments=sample_treatments
        )
        print(f"✅ Test PDF generated: {pdf_path}")
    except Exception as e:
        print(f"❌ Error generating test PDF: {e}")
