import pymupdf
from rapidocr import RapidOCR
import json
import numpy as np

filepath = r"C:\Users\Sheewakoti-Manish\Documents\My-Codes\Sharp-Blue-Tasks\Image_PDF_OCR\Ramesh S. Gaonkar Microprocessor.pdf"

doc = pymupdf.open(filepath)

# Initialize RapidOCR
ocr = RapidOCR()

pages_data = []

for page_number, page in enumerate(doc, start=1):

    print(f"Processing page {page_number}/{len(doc)}")

    # PDF ko harek page laii, image ma render garnu parni raixa
    pix = page.get_pixmap(dpi=200, colorspace=pymupdf.csRGB, alpha=False)

    # Tespaxi image laii array ko form ma convert garnu parni raixa, using NumPy
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
    # Perform OCR
    result = ocr(img)
    extracted_text = ""
    if result and result.txts:
        extracted_text = "\n".join(result.txts)
    page_data = {"page_number": page_number, "text": extracted_text}
    pages_data.append(page_data)

# Final JSON structure
output_data = {"total_pages": len(doc), "pages": pages_data}

with open("output_pdf_data.json", "w", encoding="utf-8") as file:
    json.dump(output_data, file, indent=4, ensure_ascii=False)

doc.close()

print("Page-wise OCR data saved successfully!")
