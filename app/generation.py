
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Read the API key from the .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from the .env file")


# Connect to Gemini
client = genai.Client(api_key=api_key)


def generate_answer(question, retrieved_chunks):
    """
    Generate an answer using only the retrieved policy sections.
    """

    evidence = []

    for index, chunk in enumerate(retrieved_chunks):
        evidence.append({
            "index": index,
            "doc_id": chunk["doc_id"],
            "section": chunk["section"],
            "text": chunk["text"]
        })

    prompt = f"""
You are a company policy question-answering assistant.

Answer the employee's question using ONLY the policy evidence below.

Rules:
1. Do not use outside knowledge.
2. Do not invent policy details.
3. If the evidence does not clearly answer the question,
   return answered=false.
4. If refusing, give a short explanation.
5. If answering, identify the indexes of the evidence
   sections that directly support your answer.
6. Do not invent citations or quotations.
7. Answer every part of a multi-part question.
8. When a question provides numbers requiring calculation,
   calculate the result and state the exact amount.

EMPLOYEE QUESTION:
{question}

POLICY EVIDENCE:
{json.dumps(evidence, ensure_ascii=False)}

Return ONLY valid JSON in this format:

{{
    "answered": true,
    "answer": "Your answer here",
    "used_evidence": [0]
}}

For a refusal, use:

{{
    "answered": false,
    "answer": "The supplied policies do not cover this question.",
    "used_evidence": []
}}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0
        )
    )

    result = json.loads(response.text)

    answered = result["answered"]
    answer = result["answer"]
    used_evidence = result["used_evidence"]

    citations = []

    if answered:
        for index in used_evidence:
            if not isinstance(index, int) or not (0 <= index < len(retrieved_chunks)):
                raise ValueError("Gemini returned an invalid evidence index")

            chunk = retrieved_chunks[index]

            citations.append({
                "doc_id": chunk["doc_id"],
                "section": chunk["section"],
                "quote": chunk["text"]
            })

        if not citations:
            raise ValueError("An answered response must have citations")

    return {
        "answered": answered,
        "answer": answer,
        "citations": citations
    }
