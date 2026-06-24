import pymupdf
import sys

def read_pdf(file_path):
    doc = pymupdf.open(file_path)
    full_text = ""
    
    for page_num, page in enumerate(doc):
        text = page.get_text()
        full_text += f"\n--- Page {page_num + 1} ---\n"
        full_text += text
    
    doc.close()
    return full_text

if __name__ == "__main__":
    path = sys.argv[1]
    text = read_pdf(path)
    print(text[:2000])
    print(f"\n\nTotal characters extracted: {len(text)}")