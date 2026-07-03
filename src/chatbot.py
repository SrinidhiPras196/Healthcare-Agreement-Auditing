import json
import re
from config import (
    gemini_client,
    embedding_model,
    collection,
)

#check if its audit
def is_audit_question(question):

    pattern = r"checklist\s*(\d+)"

    match = re.search(pattern, question.lower())

    if match:
        return int(match.group(1))

    return None


def get_check(check_no):

    for result in audit_results:

        if result["check_no"] == check_no:

            return result

    return None


def retrieve_chunk(collection,chunk_id):

    result = collection.get(ids=[chunk_id])

    return result["documents"][0]

def ask_gemini(gemini_client,prompt):

    response = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text


def build_audit_prompt(user_question,audit_result, clause):

    return f"""
You are explaining a healthcare audit result.

The user has a question about the previous audit result.
User Question:
{user_question}

Audit Result:

Check Number:
{audit_result["check_no"]}

Checklist Item:
{audit_result["check"]}

Status:
{audit_result["status"]}

Audit Reason:
{audit_result["reason"]}

Relevant Agreement Clause

{clause}

Answer the user's question using the audit result and the agreement clause.

Do not change the audit decision.
Only explain it.
"""

def answer_audit_question(collection,gemini_client,question,check_no):

    audit = get_check(check_no)

    if audit is None:
        return "Invalid check number."

    if audit["chunk_id"] is None:
        return (
            f"Check {check_no} was evaluated directly using document comparison.\n\n"
            f"Status: {audit['status']}\n"
            f"Reason: {audit['reason']}"
        )

    clause = retrieve_chunk(collection,audit["chunk_id"])

    prompt = build_audit_prompt(question,audit, clause)

    return ask_gemini(gemini_client,prompt)




#code for general qs

def retrieve_clauses(collection,embedding_model,question, k=2):

    query_embedding = embedding_model.encode(question).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )

    return results

def build_context(results):

    documents = results["documents"][0]
    ids = results["ids"][0]
    metadata = results["metadatas"][0]

    context = ""

    for doc_id, doc, meta in zip(ids, documents, metadata):

        context += f"""
            Chunk ID: {doc_id}
            Clause Number: {meta["clause_number"]}

            {doc}

            ----------------------------------------
        """         

    return context

def build_prompt(question, context):

    return f"""
        You are a healthcare agreement assistant.

        Use ONLY the agreement clauses below.

        Agreement Clauses:

        {context}

        User Question:

        {question}

        If the answer is not present in the agreement, say that the agreement does not provide that information.
        Answer clearly and concisely.
        """


def answer_general_question(collection, embedding_model, gemini_client,question):

    results = retrieve_clauses(collection,embedding_model,question)

    context = build_context(results)

    prompt = build_prompt(question, context)

    return ask_gemini(gemini_client,prompt)


def chatbot(question):

   
    global audit_results

    try:
        with open("outputs/audit_result.json", "r") as file:
            audit_results = json.load(file)

    except FileNotFoundError:
        return "Please run the audit first. No audit results were found."


    check_no = is_audit_question(question)

    if check_no is not None:
        return answer_audit_question(collection,gemini_client,question,check_no)

    return answer_general_question(collection, embedding_model, gemini_client,question)

def run_chatbot():

    print("=" * 60)
    print("Healthcare Agreement Chatbot")
    print("Type 'exit' to quit.")
    print("=" * 60)

    while True:

        question = input("\nYou: ")

        if question.lower() == "exit":
            print("\nAssistant: Goodbye!")
            break

        answer = chatbot(question)

        print("\nAssistant:")
        print(answer)

if __name__ == "__main__":
    run_chatbot()
