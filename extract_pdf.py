import sys
try:
    import PyPDF2
    print("PyPDF2 available", file=sys.stderr)
    reader = PyPDF2.PdfReader("Структурирование, разметка и обогащение данных.pdf")
    print("Pages:", len(reader.pages), file=sys.stderr)
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        print(f"=== PAGE {i+1} ===")
        print(text if text else "[NO TEXT]")
except Exception as e:
    print("Error:", e, file=sys.stderr)
