import docx

doc = docx.Document()
doc.add_heading('John Doe', 0)
doc.add_paragraph('john.doe@example.com | (+1) 123-456-7890 | New York, NY')

doc.add_heading('Education', level=1)
doc.add_paragraph('Harvard University, B.S. Computer Science, 2020')

doc.add_heading('Experience', level=1)
doc.add_paragraph('Software Engineer at Tech Corp (2020-Present)')
doc.add_paragraph('Implemented CLI tools for automation.')

doc.save('sample_cv.docx')
print("Created sample_cv.docx")
