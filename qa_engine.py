from dotenv import load_dotenv
from openai import OpenAI
import pymupdf

load_dotenv()
client = OpenAI()

def read_pdf(file_path):
    doc = pymupdf.open(file_path)
    full_text = ""
    for page_num, page in enumerate(doc):
        text = page.get_text()
        full_text += f"\n--- Page {page_num + 1} ---\n"
        full_text += text
    doc.close()
    return full_text

def ask_question(pdf_path, question):
    print(f"\nReading PDF...")
    text = read_pdf(pdf_path)
    
    print(f"Thinking...")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": """You are a helpful document assistant. 
                You answer questions about documents accurately and concisely.
                If the answer is not in the document, say so clearly."""
            },
            {
                "role": "user",
                "content": f"""Here is the document content:

{text}

Question: {question}

Please answer based only on the document content above."""
            }
        ]
    )
    
    return response.choices[0].message.content

if __name__ == "__main__":
    import sys
    
    pdf_path = sys.argv[1]
    
    print("Document Q&A System")
    print("=" * 40)
    print("Type your question and press Enter.")
    print("Type 'quit' to exit.")
    print("=" * 40)
    
    while True:
        question = input("\nYour question: ")
        
        if question.lower() == "quit":
            print("Goodbye!")
            break
            
        if question.strip() == "":
            continue
            
        answer = ask_question(pdf_path, question)
        print(f"\nAnswer: {answer}")