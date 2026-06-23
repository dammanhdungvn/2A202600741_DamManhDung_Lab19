import os

txt_path = "dataset/doc_50.txt"
with open(txt_path, "rb") as f:
    data = f.read()

# Let's search for %PDF start signature
pdf_start = data.find(b"%PDF-")
print("Found %PDF- at offset:", pdf_start)
if pdf_start != -1:
    print("Length of PDF data:", len(data) - pdf_start)
    # Save the extracted PDF
    with open("scratch/test_extracted.pdf", "wb") as f_pdf:
        f_pdf.write(data[pdf_start:])
    
    # Try parsing it with pdfplumber
    try:
        import pdfplumber
        with pdfplumber.open("scratch/test_extracted.pdf") as pdf:
            print("Successfully opened PDF! Number of pages:", len(pdf.pages))
            first_page_text = pdf.pages[0].extract_text()
            print("First page text snippet:", first_page_text[:300] if first_page_text else "None")
    except Exception as e:
        print("Error opening/extracting PDF:", e)
else:
    # Check if there are raw binary elements
    print("No %PDF- found. Let's see first 1000 bytes:")
    print(data[:1000])
