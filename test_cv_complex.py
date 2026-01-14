import docx

doc = docx.Document()
doc.add_heading('Jane Doe', 0)
doc.add_paragraph('Skills:', style='Heading 2')

# Bullet points
doc.add_paragraph('Python', style='List Bullet')
doc.add_paragraph('Docker', style='List Bullet')
doc.add_paragraph('Kubernetes', style='List Bullet')

doc.add_paragraph('Certifications:', style='Heading 2')

# Table
table = doc.add_table(rows=1, cols=2)
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Year'
hdr_cells[1].text = 'Certification'

row_cells = table.add_row().cells
row_cells[0].text = '2023'
row_cells[1].text = 'AWS Professional'
row_cells = table.add_row().cells
row_cells[0].text = '2022'
row_cells[1].text = 'CKA'

doc.save('sample_cv_advanced.docx')
print("Created sample_cv_advanced.docx")
