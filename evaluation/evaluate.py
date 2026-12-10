
import csv
import requests


API_URL = "http://127.0.0.1:8000/ask"


# Expected facts and citations come from the supplied policy documents.
TEST_CASES = [
    {
        "id": 1,
        "question": "How many days of annual leave do I get after my probation ends?",
        "expected_answered": True,
        "terms": ["20 working days"],
        "citations": ["01_annual_leave_policy#3"],
    },
    {
        "id": 2,
        "question": "How many unused leave days can I carry over into next year, and when do I have to use them?",
        "expected_answered": True,
        "terms": ["5", "31 march"],
        "citations": ["01_annual_leave_policy#5"],
    },
    {
        "id": 3,
        "question": "When do I need a medical certificate for sick leave?",
        "expected_answered": True,
        "terms": ["2 consecutive working days"],
        "citations": ["02_sick_leave_policy#3"],
    },
    {
        "id": 4,
        "question": "Which days am I expected to be in the office?",
        "expected_answered": True,
        "terms": ["tuesday", "thursday"],
        "citations": ["03_remote_and_hybrid_work_policy#1"],
    },
    {
        "id": 5,
        "question": "How far in advance do I need to request an international trip?",
        "expected_answered": True,
        "terms": ["21 days"],
        "citations": ["04_business_travel_policy#2"],
    },
    {
        "id": 6,
        "question": "What is the deadline for submitting an expense claim?",
        "expected_answered": True,
        "terms": ["30 days"],
        "citations": ["05_expense_reimbursement_policy#2"],
    },
    {
        "id": 7,
        "question": "I lost my work laptop. What should I do?",
        "expected_answered": True,
        "terms": ["it support", "24 hours"],
        "citations": ["06_it_equipment_and_security_policy#2"],
    },
    {
        "id": 8,
        "question": "What is my yearly budget for training and courses?",
        "expected_answered": True,
        "terms": ["400,000"],
        "citations": ["07_learning_and_development_policy#1"],
    },
    {
        "id": 9,
        "question": "How much paternity leave do I get?",
        "expected_answered": True,
        "terms": ["10 working days"],
        "citations": ["08_parental_leave_policy#2"],
    },
    {
        "id": 10,
        "question": "A supplier sent me a gift worth NGN 25,000. Can I keep it?",
        "expected_answered": True,
        "terms": ["15,000", "5 working days", "compliance"],
        "citations": ["09_code_of_conduct_gifts_policy#2"],
    },
    {
        "id": 11,
        "question": "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit, and who needs to approve my claim?",
        "expected_answered": True,
        "terms": ["80,000", "manager", "finance"],
        "citations": [
            "04_business_travel_policy#4",
            "05_expense_reimbursement_policy#3",
        ],
    },
    {
        "id": 12,
        "question": "The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what do I owe, and what happens to my unused annual leave?",
        "expected_answered": True,
        "terms": ["150,000", "50%", "basic daily rate"],
        "citations": [
            "07_learning_and_development_policy#4",
            "01_annual_leave_policy#6",
        ],
    },
    {
        "id": 13,
        "question": "What percentage of my salary does the company contribute to my pension?",
        "expected_answered": False,
        "terms": [],
        "citations": [],
    },
    {
        "id": 14,
        "question": "Can I bring my dog to the office?",
        "expected_answered": False,
        "terms": [],
        "citations": [],
    },
    {
        "id": 15,
        "question": "What is the vesting schedule for employee stock options?",
        "expected_answered": False,
        "terms": [],
        "citations": [],
    },
]


def evaluate_case(test_case):
    question = test_case["question"]

    try:
        response = requests.post(
            API_URL,
            json={"question": question},
            timeout=60
        )

        if response.status_code != 200:
            return {
                "id": test_case["id"],
                "question": question,
                "answered": "",
                "answer": "",
                "citations": "",
                "outcome": "incorrect",
                "notes": f"API returned HTTP {response.status_code}",
            }

        data = response.json()

    except Exception as error:
        return {
            "id": test_case["id"],
            "question": question,
            "answered": "",
            "answer": "",
            "citations": "",
            "outcome": "incorrect",
            "notes": f"Request failed: {error}",
        }

    answered = data.get("answered", False)
    answer = data.get("answer", "")
    citation_items = data.get("citations", [])

    citation_ids = [
        f"{item['doc_id']}#{item['section']}"
        for item in citation_items
    ]

    citation_text = ";".join(citation_ids)

    # Questions that should be refused
    if not test_case["expected_answered"]:
        if answered is False and not citation_items:
            outcome = "correct_refusal"
            notes = ""
        elif answered is True:
            outcome = "missed_refusal"
            notes = "The assistant answered a question not covered by the policies."
        else:
            outcome = "wrong_refusal"
            notes = "The refusal response did not have the required empty citations."

    # Questions that should be answered
    elif answered is False:
        outcome = "wrong_refusal"
        notes = "The assistant refused a question covered by the policies."

    else:
        answer_lower = answer.lower()

        matched_terms = [
            term for term in test_case["terms"]
            if term.lower() in answer_lower
        ]

        matched_citations = [
            citation for citation in test_case["citations"]
            if citation in citation_ids
        ]

        all_terms_found = len(matched_terms) == len(test_case["terms"])
        all_citations_found = len(matched_citations) == len(test_case["citations"])

        if all_terms_found and all_citations_found:
            outcome = "correct"
            notes = ""
        elif matched_terms or matched_citations:
            outcome = "partially_correct"
            notes = "Some expected facts or citations are missing. Review manually."
        else:
            outcome = "incorrect"
            notes = "Expected facts and citations were not found. Review manually."

    return {
        "id": test_case["id"],
        "question": question,
        "answered": answered,
        "answer": answer,
        "citations": citation_text,
        "outcome": outcome,
        "notes": notes,
    }


def main():
    results = []

    for test_case in TEST_CASES:
        print(f"Testing question {test_case['id']}/15...")

        result = evaluate_case(test_case)
        results.append(result)

        print("Outcome:", result["outcome"])

    columns = [
        "id",
        "question",
        "answered",
        "answer",
        "citations",
        "outcome",
        "notes",
    ]

    with open("results.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(results)

    correct = sum(r["outcome"] == "correct" for r in results)
    correct_refusals = sum(
        r["outcome"] == "correct_refusal" for r in results
    )
    failures = len(results) - correct - correct_refusals

    print("\n========== EVALUATION SUMMARY ==========")
    print("Total questions:", len(results))
    print("Correct answers:", correct)
    print("Correct refusals:", correct_refusals)
    print("Failures:", failures)
    print("\nResults saved to results.csv")


if __name__ == "__main__":
    main()
