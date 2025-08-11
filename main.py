from flask import Flask, request, send_file
from dotenv import load_dotenv
from flask_cors import CORS
import controller

load_dotenv()

app = Flask(__name__)
CORS(app)

@app.route("/")
def home(): 
    return "home"

@app.route("/summarize", methods=["POST"])
def summarize_document():
    if 'file' not in request.files:
        return 'no file found', 400
    
    doc = request.files['file']

    if doc.filename == '':
        return 'doc has no name', 400
    
    summary_text = controller.get_summary_text(doc)

    pdf_buffer = controller.create_pdf_in_memory(summary_text)
    
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="summary.pdf",
        mimetype="application/pdf"
    )

if __name__ == '__main__':
    app.run(port=8000)
