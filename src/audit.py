from datetime import datetime
import json
from config import (
    gemini_client,
    embedding_model,
    collection,
)


# Helper Functionss

def load_json(file_path):
    with open(file_path, "r") as f:
        return json.load(f)

def dates_match(referral_date, invoice_date):

    referral_date = datetime.strptime(referral_date.strip(), "%B %d, %Y")
    invoice_date = datetime.strptime(invoice_date.strip(), "%B %d, %Y")

    return referral_date.date() == invoice_date.date()

# Retrieve Relevant Clauses

def retrieve_relevant_clauses(collection,embedding_model,query, k=1):

    query_embedding = embedding_model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k,
        
    )

    return results

def build_prompt(referral, invoice, check, agreement_context):

    return f"""
    You are a healthcare agreement auditor.

    Referral JSON:
    {json.dumps(referral, indent=2)}

    Invoice JSON:
    {json.dumps(invoice, indent=2)}

    Checklist Item:
    {check}

    Relevant Agreement Clauses:
    {agreement_context}

    Based only on the referral, invoice and agreement clauses above,
    determine whether the checklist item passes or fails.

    Return ONLY valid JSON.
    Do not include markdown.
    Do not include explanations outside the JSON.

    The chunk_id must exactly match one of the Chunk IDs provided above.

    Format:

    {{
        "check": "{check}",
        "status": "PASS or FAIL",
        "reason": "Short explanation",
        "chunk_id": "clause_1"
    }}
"""

def audit_with_gemini(gemini_client,prompt):
    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text



# Hardcoded Referral JSON


def run_audit():

    

    referral = load_json("outputs/referral.json")
    invoice = load_json("outputs/invoice.json")

    checklist = [

        "Is the laboratory an authorized referral provider?", #doubt

        "Does the laboratory support the requested diagnostic test?",

        "Is the billing process compliant with the agreement?",

        "Is patient information consistent across referral and invoice?",

        "Do the referral and invoice dates match?"

    ]





    # -----------------------------------
    # Audit Loop
    # -----------------------------------

    audit_results = [] #to finally dump all data into json

    print("\n")
    print("=" * 70)
    print("HEALTHCARE AGREEMENT AUDIT")
    print("=" * 70)
    

    for i, check in enumerate(checklist, start=1):

        print(f"\nCHECK {i}")
        print("-" * 70)
        print(check)
        if check == "Is patient information consistent across referral and invoice?":
            status = "PASS" if referral.get("patient_name") == invoice["patient_name"] else "FAIL"

            reason = (
                "Patient names match."
                if status == "PASS"
                else "Patient names do not match."
            )

            result = {
                "check_no": i,
                "check": check,
                "status": status,
                "reason": reason,
                "chunk_id": None
            }

            audit_results.append(result)

            print(json.dumps(result, indent=4))

            continue

        # -----------------------------------
        # Date Validation
        # -----------------------------------
        elif check == "Do the referral and invoice dates match?":
            status = "PASS" if dates_match(referral["date"], invoice["drawn_at"]["date"]) else "FAIL"

            reason = (
                "Referral and invoice dates match."
                if status == "PASS"
                else "Referral and invoice dates do not match."
            )

            result = {
                "check_no": i,
                "check": check,
                "status": status,
                "reason": reason,
                "chunk_id": None
            }

            audit_results.append(result)

            print(json.dumps(result, indent=4))

            continue
        
        #gemini+RAG

        results = retrieve_relevant_clauses(collection,embedding_model,check)

        documents = results["documents"][0]
        ids = results["ids"][0]
        metadata = results["metadatas"][0]

        print("\nRelevant Agreement Clauses:\n")

        agreement_context = ""

        for doc_id, doc, meta in zip(ids, documents, metadata):

            agreement_context += f"""
            Chunk ID: {doc_id}
            Clause Number: {meta['clause_number']}
            {doc}
            ----------------------------------------
            """

        prompt = build_prompt(
                referral,
                invoice,
                check,
                agreement_context
            )

        response = audit_with_gemini(gemini_client,prompt)

        # Remove markdown if Gemini returns ```json
        response = response.replace("```json", "")
        response = response.replace("```", "")
        response = response.strip()

        result = json.loads(response)

        # Add check number
        result["check_no"] = i

        audit_results.append(result)

        print(json.dumps(result, indent=4))

    with open("outputs/audit_result.json", "w", encoding="utf-8") as file:
        json.dump(audit_results, file, indent=4)

    print("\n" + "=" * 70)
    print("Audit completed successfully!")
    print("Results saved to outputs/audit_result.json")
    return audit_results


if __name__=="__main__":
    run_audit()