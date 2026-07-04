from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
import io

class PDFReportGenerator:
    @staticmethod
    def generate_dashboard_report(data):
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=24,
            textColor=colors.HexColor('#2563EB'),
            alignment=1,
            spaceAfter=30
        )
        title = Paragraph("Hotel Management Dashboard Report", title_style)
        story.append(title)
        
        
        summary_data = [
            ['Total Revenue', f'रु {data["total_revenue"]:,.2f}'],
            ['Total Bookings', str(data['total_bookings'])],
            ['Occupancy Rate', f"{data['occupancy_rate']}%"],
            ['Active Guests', str(data['active_guests'])]
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563EB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 20))
        
        
        story.append(Paragraph("Top Customers", styles['Heading2']))
        story.append(Spacer(1, 10))
        
        customer_data = [['Customer', 'Bookings', 'Total Spent']]
        for customer in data['top_customers']:
            customer_data.append([
                customer['name'],
                str(customer['bookings']),
                f'रु {customer["spent"]:,.2f}'
            ])
        
        customer_table = Table(customer_data, colWidths=[2.5*inch, 1.5*inch, 2*inch])
        customer_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(customer_table)
        
        doc.build(story)
        buffer.seek(0)
        return buffer