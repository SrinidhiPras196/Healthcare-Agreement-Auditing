import fitz
import json
from config import gemini_client
from google.genai import types
import os
from dotenv import load_dotenv



def extract_pdf_text(pdf_path):

    doc = fitz.open(pdf_path)

    text = ""

    for page in doc:
        text += page.get_text() + "\n"

    doc.close()

    return text


# -------------------------------------------------
# Extract Referral Information
# -------------------------------------------------

def extract_referral(pdf_path):

    text = extract_pdf_text(pdf_path)

    prompt = f"""
You are an expert healthcare document extraction assistant.

Extract ONLY the following entities.

Return ONLY valid JSON.

{{
    "hospital_name": null,
    "patient_name": null,
    "gender": null,
    "dob": null,
    "doctor":null,
    "address": null,
    "phone": null,
    "test": null,
    "allergies": null,
    "insurance_info": null,
    "lab":null,
    "date":null
}}

Extract the following fields exactly as they appear in the document.

Rules:
- Return ONLY valid JSON.
- Do not infer or guess values.
- If a field is absent, return null.
- Preserve the original formatting of extracted values.
- Do not normalize dates or names.
- just take the test type alone no need for bill and other fields inside test.
- just get primary insurance from the pdf and put in insurance_info field.

Document:

{text}
"""
    response = gemini_client.models.generate_content(

        model="gemini-2.5-flash",

        contents=prompt,

        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )

    )

    response_text = response.text.strip()

    if response_text.startswith("```"):
 
        response_text = (
            response_text
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

    try:
        extracted_data = json.loads(response_text)
    except json.JSONDecodeError:
        print("Gemini returned invalid JSON.")
        print(response_text)
        return None

    return extracted_data
    

# -------------------------------------------------
# Main
# -------------------------------------------------

def extract_referral_data():
    pdf_path = "data/referral.pdf"

    extracted_data = extract_referral(pdf_path)

    with open("outputs/referral.json", "w") as f:
        json.dump(extracted_data, f, indent=4)

    return extracted_data

if __name__=="__main__":
    extract_referral_data()