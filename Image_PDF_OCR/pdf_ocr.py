import pymupdf
from pymupdf4llm.ocr import rapidocr_api

filepath = r"C:\Users\Sheewakoti-Manish\Documents\My-Codes\Sharp-Blue-Tasks\Image_PDF_OCR\Library_Management_System_OOP_Report.pdf"
doc = pymupdf.open(filepath)

md_text = doc.to_markdown(
    force_ocr = True, 
    ocr_function = rapidocr_api.exec_ocr, 
    ocr_language = "eng"
    )
with open("output_pdf.txt", "w", encoding="utf-8") as file:
    # wb = writing in binary format
    file.write(md_text)
print("Output saved in Txt file successfully.")