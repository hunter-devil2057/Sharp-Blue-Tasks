import pymupdf
from pymupdf4llm.ocr import rapidocr_api
import json

filepath = r"C:\Users\Sheewakoti-Manish\Documents\My-Codes\Sharp-Blue-Tasks\Image_PDF_OCR\Library_Management_System_OOPp_Report.pdf"
doc = pymupdf.open(filepath)
print(doc)

if doc:
    pages_data = []
    for page_number, page in enumerate(doc, start=1):
        print(f"Processing page {page_number}/{len(doc)}")
        # Perform OCR using RapidOCR
        rapidocr_api.exec_ocr(page, dpi=300, language="eng")

        # Get Extracted Text
        extracted_text = page.get_text("text")

        # Storing out the page number and extracted text
        page_data = {"page_number": page_number, "text": extracted_text}
        pages_data.append(page_data)
else:
    print("Sorry, File not found")

# Final JSON Structure
output_data = {"total_pages": len(doc), "pages": pages_data}

with open("output_pdf.json", "w", encoding="utf-8") as file:
    # Writing in JSON format
    json.dump(output_data, file, indent=4, ensure_ascii=False)

doc.close()

print("Page-wise OCR data saved successfully!")