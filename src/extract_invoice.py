import fitz
import json
import os
from dotenv import load_dotenv
from config import gemini_client
from google.genai import types

#let this be in global, else the env variable reloads again and lot of clients created



def extract_pdf_text(pdf_path):

    doc = fitz.open(pdf_path)

    text = ""

    for page in doc:
        text += page.get_text() + "\n"

    doc.close()

    return text



def extract_bill(pdf_path):

    text = extract_pdf_text(pdf_path)

    prompt = f"""
You are an expert medical invoice extraction assistant.

Extract ONLY the following information.

Return ONLY valid JSON.

Use this exact JSON format:

{{
    "test_type": null,
    "patient_name": null,
    "hospital_name": null,

    "drawn_by": null,

    "drawn_at": {{
        "date": null,
        "time": null
    }},

    "bill_info": {{
        "base_cost": null,
        "extra_fees": null,
        "net_total": null
    }},

    "performed_by": null,

    "insurance_coverage_applied": null
}}

Instructions:
- Return ONLY valid JSON.
- If a field is missing return null.
- Do not guess values.

Invoice:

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
        bill_data = json.loads(response_text)
    except json.JSONDecodeError:
        print("Invalid JSON returned by Gemini.")
        print(response_text)
        return None

    return bill_data


def extract_invoice_data():

    pdf_path = "data/bill.pdf"

    extracted_data = extract_bill(pdf_path)

    os.makedirs("outputs", exist_ok=True)

    with open("outputs/invoice.json", "w") as f:
        json.dump(extracted_data, f, indent=4)

    return extracted_data
    

if __name__=="__main__":
    extract_invoice_data()