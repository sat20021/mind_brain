#!/usr/bin/env python3
"""
Export Manager for Meeting Brain Backend
Provides comprehensive export capabilities for meeting data in various formats:
PDF, Excel, CSV, and JSON with professional formatting.
"""

import os
import json
import csv
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
import pandas as pd
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ExportOptions:
    """Configuration options for exports"""
    include_audio_analysis: bool = True
    include_speaker_details: bool = True
    include_action_items: bool = True
    include_key_points: bool = True
    include_participants: bool = True
    include_metadata: bool = True
    page_size: str = "A4"  # A4 or letter
    orientation: str = "portrait"  # portrait or landscape
    font_size: int = 11
    company_logo: Optional[str] = None
    custom_header: Optional[str] = None
    custom_footer: Optional[str] = None

class ExportManager:
    """Manages export of meeting data in various formats"""
    
    def __init__(self, output_directory: str = "./exports"):
        self.output_directory = output_directory
        self._ensure_output_directory()
    
    def _ensure_output_directory(self):
        """Create output directory if it doesn't exist"""
        if not os.path.exists(self.output_directory):
            os.makedirs(self.output_directory)
            logger.info(f"📁 Created export directory: {self.output_directory}")
    
    async def export_meeting_to_pdf(self, meeting_data: Dict[str, Any], 
                                   options: ExportOptions = None) -> str:
        """
        Export meeting data to PDF format
        
        Args:
            meeting_data: Meeting data dictionary
            options: Export configuration options
        
        Returns:
            Path to generated PDF file
        """
        try:
            if options is None:
                options = ExportOptions()
            
            # Generate filename
            meeting_id = meeting_data.get("meeting_id", "unknown")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_{meeting_id}_{timestamp}.pdf"
            filepath = os.path.join(self.output_directory, filename)
            
            logger.info(f"📄 Generating PDF export: {filename}")
            
            # Create PDF document
            if options.page_size == "A4":
                pagesize = A4
            else:
                pagesize = letter
            
            doc = SimpleDocTemplate(filepath, pagesize=pagesize)
            story = []
            
            # Add content to PDF
            story.extend(self._create_pdf_header(meeting_data, options))
            story.extend(self._create_pdf_summary(meeting_data, options))
            story.extend(self._create_pdf_action_items(meeting_data, options))
            story.extend(self._create_pdf_key_points(meeting_data, options))
            story.extend(self._create_pdf_participants(meeting_data, options))
            story.extend(self._create_pdf_metadata(meeting_data, options))
            
            # Build PDF
            doc.build(story)
            
            logger.info(f"✅ PDF export completed: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ PDF export failed: {e}")
            raise
    
    def _create_pdf_header(self, meeting_data: Dict[str, Any], 
                          options: ExportOptions) -> List:
        """Create PDF header section"""
        elements = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        title_text = options.custom_header or f"Meeting Summary Report"
        elements.append(Paragraph(title_text, title_style))
        
        # Meeting ID and date
        meeting_id = meeting_data.get("meeting_id", "Unknown")
        timestamp = meeting_data.get("timestamp", datetime.now().isoformat())
        
        info_style = ParagraphStyle(
            'Info',
            parent=styles['Normal'],
            fontSize=12,
            spaceAfter=10,
            alignment=TA_CENTER
        )
        
        elements.append(Paragraph(f"Meeting ID: {meeting_id}", info_style))
        elements.append(Paragraph(f"Generated: {timestamp}", info_style))
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _create_pdf_summary(self, meeting_data: Dict[str, Any], 
                           options: ExportOptions) -> List:
        """Create PDF summary section"""
        elements = []
        styles = getSampleStyleSheet()
        
        # Section header
        header_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            textColor=colors.darkgreen
        )
        
        elements.append(Paragraph("Meeting Summary", header_style))
        
        # Summary text
        summary = meeting_data.get("summary", "No summary available")
        summary_style = styles['Normal']
        elements.append(Paragraph(summary, summary_style))
        elements.append(Spacer(1, 15))
        
        return elements
    
    def _create_pdf_action_items(self, meeting_data: Dict[str, Any], 
                                options: ExportOptions) -> List:
        """Create PDF action items section"""
        elements = []
        styles = getSampleStyleSheet()
        
        if not options.include_action_items:
            return elements
        
        # Section header
        header_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            textColor=colors.darkgreen
        )
        
        elements.append(Paragraph("Action Items", header_style))
        
        # Action items table
        action_items = meeting_data.get("action_items", [])
        if action_items:
            # Create table data
            table_data = [["Task", "Assignee", "Priority", "Due Date"]]
            for item in action_items:
                table_data.append([
                    item.get("task", ""),
                    item.get("assignee", ""),
                    item.get("priority", ""),
                    item.get("due_date", "")
                ])
            
            # Create table
            table = Table(table_data, colWidths=[3*inch, 1.5*inch, 1*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
        else:
            elements.append(Paragraph("No action items identified", styles['Normal']))
        
        elements.append(Spacer(1, 15))
        return elements
    
    def _create_pdf_key_points(self, meeting_data: Dict[str, Any], 
                              options: ExportOptions) -> List:
        """Create PDF key points section"""
        elements = []
        styles = getSampleStyleSheet()
        
        if not options.include_key_points:
            return elements
        
        # Section header
        header_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            textColor=colors.darkgreen
        )
        
        elements.append(Paragraph("Key Points", header_style))
        
        # Key points list
        key_points = meeting_data.get("key_points", [])
        if key_points:
            for i, point in enumerate(key_points, 1):
                point_text = f"• {point}"
                elements.append(Paragraph(point_text, styles['Normal']))
        else:
            elements.append(Paragraph("No key points identified", styles['Normal']))
        
        elements.append(Spacer(1, 15))
        return elements
    
    def _create_pdf_participants(self, meeting_data: Dict[str, Any], 
                                options: ExportOptions) -> List:
        """Create PDF participants section"""
        elements = []
        styles = getSampleStyleSheet()
        
        if not options.include_participants:
            return elements
        
        # Section header
        header_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            textColor=colors.darkgreen
        )
        
        elements.append(Paragraph("Participants", header_style))
        
        # Participants list
        participants = meeting_data.get("participants", [])
        if participants:
            for participant in participants:
                participant_text = f"• {participant}"
                elements.append(Paragraph(participant_text, styles['Normal']))
        else:
            elements.append(Paragraph("No participants identified", styles['Normal']))
        
        elements.append(Spacer(1, 15))
        return elements
    
    def _create_pdf_metadata(self, meeting_data: Dict[str, Any], 
                            options: ExportOptions) -> List:
        """Create PDF metadata section"""
        elements = []
        styles = getSampleStyleSheet()
        
        if not options.include_metadata:
            return elements
        
        # Section header
        header_style = ParagraphStyle(
            'SectionHeader',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=10,
            textColor=colors.darkgreen
        )
        
        elements.append(Paragraph("Meeting Details", header_style))
        
        # Metadata table
        metadata_data = [
            ["Duration", meeting_data.get("duration", "Unknown")],
            ["Language", meeting_data.get("language", "Unknown")],
            ["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
        ]
        
        table = Table(metadata_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        return elements
    
    async def export_meeting_to_excel(self, meeting_data: Dict[str, Any], 
                                     options: ExportOptions = None) -> str:
        """
        Export meeting data to Excel format
        
        Args:
            meeting_data: Meeting data dictionary
            options: Export configuration options
        
        Returns:
            Path to generated Excel file
        """
        try:
            if options is None:
                options = ExportOptions()
            
            # Generate filename
            meeting_id = meeting_data.get("meeting_id", "unknown")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_{meeting_id}_{timestamp}.xlsx"
            filepath = os.path.join(self.output_directory, filename)
            
            logger.info(f"📊 Generating Excel export: {filename}")
            
            # Create workbook
            wb = openpyxl.Workbook()
            
            # Summary sheet
            self._create_excel_summary_sheet(wb, meeting_data, options)
            
            # Action items sheet
            if options.include_action_items:
                self._create_excel_action_items_sheet(wb, meeting_data)
            
            # Key points sheet
            if options.include_key_points:
                self._create_excel_key_points_sheet(wb, meeting_data)
            
            # Participants sheet
            if options.include_participants:
                self._create_excel_participants_sheet(wb, meeting_data)
            
            # Save workbook
            wb.save(filepath)
            
            logger.info(f"✅ Excel export completed: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ Excel export failed: {e}")
            raise
    
    def _create_excel_summary_sheet(self, wb, meeting_data: Dict[str, Any], 
                                   options: ExportOptions):
        """Create Excel summary sheet"""
        ws = wb.active
        ws.title = "Meeting Summary"
        
        # Header styling
        header_font = Font(bold=True, size=14, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        # Title
        ws['A1'] = "Meeting Summary Report"
        ws['A1'].font = Font(bold=True, size=16, color="366092")
        ws.merge_cells('A1:D1')
        
        # Meeting info
        ws['A3'] = "Meeting ID:"
        ws['B3'] = meeting_data.get("meeting_id", "Unknown")
        ws['A4'] = "Generated:"
        ws['B4'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Summary
        ws['A6'] = "Summary:"
        ws['A6'].font = Font(bold=True)
        ws['B6'] = meeting_data.get("summary", "No summary available")
        ws.merge_cells('B6:D6')
        
        # Duration
        ws['A8'] = "Duration:"
        ws['A8'].font = Font(bold=True)
        ws['B8'] = meeting_data.get("duration", "Unknown")
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _create_excel_action_items_sheet(self, wb, meeting_data: Dict[str, Any]):
        """Create Excel action items sheet"""
        ws = wb.create_sheet("Action Items")
        
        # Headers
        headers = ["Task", "Assignee", "Priority", "Due Date", "Status"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.font = Font(color="FFFFFF")
        
        # Data
        action_items = meeting_data.get("action_items", [])
        for row, item in enumerate(action_items, 2):
            ws.cell(row=row, column=1, value=item.get("task", ""))
            ws.cell(row=row, column=2, value=item.get("assignee", ""))
            ws.cell(row=row, column=3, value=item.get("priority", ""))
            ws.cell(row=row, column=4, value=item.get("due_date", ""))
            ws.cell(row=row, column=5, value="Pending")
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _create_excel_key_points_sheet(self, wb, meeting_data: Dict[str, Any]):
        """Create Excel key points sheet"""
        ws = wb.create_sheet("Key Points")
        
        # Headers
        ws['A1'] = "Key Points"
        ws['A1'].font = Font(bold=True, size=14, color="366092")
        
        # Data
        key_points = meeting_data.get("key_points", [])
        for row, point in enumerate(key_points, 2):
            ws.cell(row=row, column=1, value=f"• {point}")
        
        # Auto-adjust column width
        ws.column_dimensions['A'].width = 80
    
    def _create_excel_participants_sheet(self, wb, meeting_data: Dict[str, Any]):
        """Create Excel participants sheet"""
        ws = wb.create_sheet("Participants")
        
        # Headers
        ws['A1'] = "Participants"
        ws['A1'].font = Font(bold=True, size=14, color="366092")
        
        # Data
        participants = meeting_data.get("participants", [])
        for row, participant in enumerate(participants, 2):
            ws.cell(row=row, column=1, value=participant)
        
        # Auto-adjust column width
        ws.column_dimensions['A'].width = 30
    
    async def export_meeting_to_csv(self, meeting_data: Dict[str, Any], 
                                   options: ExportOptions = None) -> str:
        """
        Export meeting data to CSV format
        
        Args:
            meeting_data: Meeting data dictionary
            options: Export configuration options
        
        Returns:
            Path to generated CSV file
        """
        try:
            if options is None:
                options = ExportOptions()
            
            # Generate filename
            meeting_id = meeting_data.get("meeting_id", "unknown")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_{meeting_id}_{timestamp}.csv"
            filepath = os.path.join(self.output_directory, filename)
            
            logger.info(f"📋 Generating CSV export: {filename}")
            
            # Create CSV data
            csv_data = []
            
            # Header
            csv_data.append(["Meeting Summary Report"])
            csv_data.append([])
            
            # Meeting info
            csv_data.append(["Meeting ID", meeting_data.get("meeting_id", "Unknown")])
            csv_data.append(["Generated", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
            csv_data.append(["Duration", meeting_data.get("duration", "Unknown")])
            csv_data.append([])
            
            # Summary
            csv_data.append(["Summary"])
            csv_data.append([meeting_data.get("summary", "No summary available")])
            csv_data.append([])
            
            # Action items
            if options.include_action_items:
                csv_data.append(["Action Items"])
                csv_data.append(["Task", "Assignee", "Priority", "Due Date"])
                action_items = meeting_data.get("action_items", [])
                for item in action_items:
                    csv_data.append([
                        item.get("task", ""),
                        item.get("assignee", ""),
                        item.get("priority", ""),
                        item.get("due_date", "")
                    ])
                csv_data.append([])
            
            # Key points
            if options.include_key_points:
                csv_data.append(["Key Points"])
                key_points = meeting_data.get("key_points", [])
                for point in key_points:
                    csv_data.append([point])
                csv_data.append([])
            
            # Participants
            if options.include_participants:
                csv_data.append(["Participants"])
                participants = meeting_data.get("participants", [])
                for participant in participants:
                    csv_data.append([participant])
            
            # Write CSV file
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerows(csv_data)
            
            logger.info(f"✅ CSV export completed: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ CSV export failed: {e}")
            raise
    
    async def export_meeting_to_json(self, meeting_data: Dict[str, Any], 
                                    options: ExportOptions = None) -> str:
        """
        Export meeting data to JSON format
        
        Args:
            meeting_data: Meeting data dictionary
            options: Export configuration options
        
        Returns:
            Path to generated JSON file
        """
        try:
            if options is None:
                options = ExportOptions()
            
            # Generate filename
            meeting_id = meeting_data.get("meeting_id", "unknown")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"meeting_{meeting_id}_{timestamp}.json"
            filepath = os.path.join(self.output_directory, filename)
            
            logger.info(f"📄 Generating JSON export: {filename}")
            
            # Prepare export data
            export_data = {
                "export_info": {
                    "format": "JSON",
                    "generated": datetime.now().isoformat(),
                    "version": "1.0"
                },
                "meeting_data": meeting_data
            }
            
            # Write JSON file
            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                json.dump(export_data, jsonfile, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ JSON export completed: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"❌ JSON export failed: {e}")
            raise
    
    async def export_all_formats(self, meeting_data: Dict[str, Any], 
                                options: ExportOptions = None) -> Dict[str, str]:
        """
        Export meeting data to all available formats
        
        Args:
            meeting_data: Meeting data dictionary
            options: Export configuration options
        
        Returns:
            Dictionary mapping format to file path
        """
        try:
            logger.info("🚀 Starting multi-format export")
            
            export_results = {}
            
            # Export to all formats
            export_results["pdf"] = await self.export_meeting_to_pdf(meeting_data, options)
            export_results["excel"] = await self.export_meeting_to_excel(meeting_data, options)
            export_results["csv"] = await self.export_meeting_to_csv(meeting_data, options)
            export_results["json"] = await self.export_meeting_to_json(meeting_data, options)
            
            logger.info(f"✅ Multi-format export completed: {len(export_results)} files")
            return export_results
            
        except Exception as e:
            logger.error(f"❌ Multi-format export failed: {e}")
            raise

# Create global export manager instance
export_manager = ExportManager()


