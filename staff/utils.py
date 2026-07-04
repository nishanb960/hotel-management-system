from openpyxl import Workbook
from django.http import HttpResponse
from datetime import datetime

def export_to_excel(data, filename):
    wb = Workbook()
    ws = wb.active
    
    
    if data:
        headers = list(data[0].keys())
        ws.append(headers)
        
        # Add data
        for row in data:
            ws.append(list(row.values()))
    
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename={filename}_{datetime.now().strftime("%Y%m%d")}.xlsx'
    wb.save(response)
    return response