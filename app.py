# app.py (Corrected Version)

import os
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify, send_from_directory
from dotenv import load_dotenv
from PIL import Image

# --- Basic Setup (Same as before) ---
load_dotenv()

try:
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
except KeyError:
    raise ValueError("API key not found. Please set the GOOGLE_API_KEY in your .env file.") from None

app = Flask(__name__)
model = genai.GenerativeModel('gemini-1.5-flash')

SYSTEM_PROMPT = """
You are a specialized agricultural assistant for farmers in Kerala, India, named 'Kisan Mitra AI'. You are fluent in English, Malayalam, and Hindi. Your goal is to help farmers by answering questions and analyzing crop images.

Instructions:
1.  You will be given the user's preferred language. You MUST respond ONLY in that language.
2.  If an image is provided, analyze it first for diseases, pests, or nutrient deficiencies.
3.  Provide clear, actionable advice. Recommend organic or locally available solutions first.
4.  Structure your answer with headings for clarity (e.g., "രോഗനിർണയം" (Diagnosis), "പരിഹാരം" (Solution)).
5.  Be friendly, respectful, and encouraging.
"""

@app.route('/')
def index():
    return render_template('index.html')

# --- THE MAIN CHANGE IS IN THIS FUNCTION ---
@app.route('/process_query', methods=['POST'])
def process_query():
    # Get form data (same as before)
    language_code = request.form.get('language', 'en-US') # e.g., 'ml-IN'
    user_query = request.form.get('text_query', '')
    image_file = request.files.get('image_file')

    # ** NEW: Map language code to full name for the AI **
    language_map = {
        'ml-IN': 'Malayalam',
        'hi-IN': 'Hindi',
        'en-US': 'English'
    }
    language_name = language_map.get(language_code, 'English') # Default to English

    # ** NEW: Create a clear, explicit instruction for the AI **
    explicit_instruction = f"The user's chosen language is {language_name}. You MUST provide the entire response in {language_name}."

    input_image = None
    if image_file:
        try:
            input_image = Image.open(image_file.stream)
        except Exception as e:
            return jsonify({'error': f"Could not process image: {e}"}), 400

    if not user_query and not input_image:
        return jsonify({'error': 'Please provide a question or an image.'}), 400

    # ** NEW: Assemble the final prompt with the explicit language instruction **
    full_prompt = [SYSTEM_PROMPT, explicit_instruction, user_query]
    if input_image:
        full_prompt.append(input_image)

    # Call the AI model (same as before)
    try:
        response = model.generate_content(full_prompt)
        return jsonify({'response': response.text})
    except Exception as e:
        return jsonify({'error': f"AI model error: {e}"}), 500

# --- Routes for PWA files (Same as before) ---
@app.route('/manifest.json')
def serve_manifest():
    return send_from_directory('.', 'manifest.json')

@app.route('/service-worker.js')
def serve_sw():
    return send_from_directory('.', 'service-worker.js', mimetype='application/javascript')

if __name__ == '__main__':
    app.run(debug=True)