import pymupdf
from pymupdf4llm.ocr import rapidocr_api

filepath = r"C:\Users\Sheewakoti-Manish\Documents\My-Codes\Sharp-Blue-Tasks\Image_PDF_OCR\KEC CN_page-0002.jpg"
doc = pymupdf.open(filepath)

md_text = doc.to_markdown(
    force_ocr = True, 
    ocr_function = rapidocr_api.exec_ocr, 
    ocr_language = "eng"
    )
with open("output.txt", "w", encoding="utf-8") as file:
    file.write(md_text)
print("Output saved in Txt file successfully.")