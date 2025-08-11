import PyPDF2
import io
import os
from openai import OpenAI
from fpdf import FPDF


def get_summary_text(file):
    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=os.getenv("DEEPSEEK_API_KEY"),
        )

        reader = PyPDF2.PdfReader(io.BytesIO(file.read()))

        full_text = ""
        for page in reader.pages:
            text = page.extract_text()
            if text:
                full_text += text + "\n"

        if len(full_text.strip()) < 100:
            return "Sorry, could not extract enough text from the PDF file."
        
        response = client.chat.completions.create(
            model="deepseek/deepseek-r1-0528:free",
            messages=[
                {
                    "role": "user",
                    "content": f"Analyze the following text and provide a summary of the key points, using language in the text:\n\n{full_text}",
                }
            ],
        )

        summary_text = response.choices[0].message.content

        if not summary_text or len(summary_text.strip()) < 10:
            return "The AI model could not create a summary from the given text."
        
        return summary_text

    except Exception as e:
        return f"Error processing the PDF file: {e}"


def create_pdf_in_memory(text):
    pdf = FPDF()
    pdf.add_page()
    
    try:
        pdf.add_font("DejaVuSans", fname="DejaVuSans.ttf", uni=True)
        pdf.set_font("DejaVuSans", size=12)
        pdf.multi_cell(0, 10, txt=text)
    except FileNotFoundError:
        pdf.set_font("Arial", size=12)
        pdf.multi_cell(0, 10, txt="Font error: 'DejaVuSans.ttf' file not found.")
    except Exception as e:
        pdf.multi_cell(0, 10, txt=f"An error occurred: {e}")

    pdf_output = pdf.output(dest="S")
    
    buffer = io.BytesIO(pdf_output)
    buffer.seek(0)
    
    return buffer
