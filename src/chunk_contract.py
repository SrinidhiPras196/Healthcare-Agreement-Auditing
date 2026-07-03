import json
import re
from pathlib import Path

from pypdf import PdfReader


# ---------------------------------------------------
# Configuration
# ---------------------------------------------------

PDF_PATH = Path("data/clinical_laboratory_agreement.pdf")
OUTPUT_PATH = Path("outputs/agreement_chunks.json")


# ---------------------------------------------------
# Step 1: Extract text from PDF
# ---------------------------------------------------

def extract_pdf_text(pdf_path: Path) -> str:
    """
    Extract all text from a PDF file.
    """
    reader = PdfReader(pdf_path)

    full_text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            full_text += page_text + "\n"

    return full_text


# ---------------------------------------------------
# Step 2: Split agreement into clause-based chunks
# ---------------------------------------------------

def chunk_agreement(text: str) -> list:
    """
    Split the agreement into numbered clauses.

    Example:
        1. Referral Framework
        2. Billing
        3. Payment
    """

    # Split whenever a numbered clause starts
    pattern = r'(?=\n\s*\d+\.\s)'

    raw_clauses = re.split(pattern, text)

    raw_clauses = [clause.strip() for clause in raw_clauses if clause.strip()]

    agreement_chunks = []

    for clause in raw_clauses:

        match = re.match(r'(\d+)\.', clause)

        if match:
            clause_number = match.group(1)
        else:
            clause_number = "unknown"

        agreement_chunks.append({
            "chunk_id": f"clause_{clause_number}",
            "clause_number": clause_number,
            "text": clause
        })

    return agreement_chunks


# ---------------------------------------------------
# Step 3: Save chunks to JSON
# ---------------------------------------------------

def save_chunks(chunks: list, output_path: Path):
    """
    Save chunked agreement into JSON.
    """

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(chunks, file, indent=4, ensure_ascii=False)


# ---------------------------------------------------
# Main
# ---------------------------------------------------

def chunk_contract():

    print("=" * 60)
    print("Healthcare Agreement Chunking")
    print("=" * 60)

    print("\nReading agreement PDF...")
    contract_text = extract_pdf_text(PDF_PATH)

    print("Chunking agreement...")
    chunks = chunk_agreement(contract_text)

    save_chunks(chunks, OUTPUT_PATH)

    print(f"\nTotal clauses found: {len(chunks)}")

    print("\nPreview:\n")

    for chunk in chunks[:3]:
        print(f"{chunk['chunk_id']}")
        print(chunk["text"][:150], "...\n")

    print(f"Chunks saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    chunk_contract()





