# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using supplied company policy documents. Answers include citations to the source policy. When the documents do not contain the requested information, the assistant refuses to guess.

## 1. Features

- Loads and processes 10 company policy documents.
- Splits policies into 48 sections (chunks).
- Uses semantic search to retrieve relevant policy sections.
- Generates answers using Google Gemini.
- Includes document ID, section number, and exact supporting quotes in citations.
- Refuses questions that cannot be answered from the supplied policies.
- Exposes a REST API using FastAPI.
- Includes an evaluation script covering all 15 supplied test questions.

## 2. Technology and Models

- **Language:** Python
- **API framework:** FastAPI
- **Embedding model:** `sentence-transformers/all-MiniLM-L6-v2`
- **Generation model:** `gemini-3.5-flash-lite`
- **Similarity method:** Cosine similarity using normalized embeddings and NumPy
- **Vector storage:** In-memory NumPy arrays
- **Environment variables:** python-dotenv

## 3. Project Structure

```text
company-policy-qa-assistant/
├── app/
│   ├── __init__.py
│   ├── embeddings.py
│   ├── generation.py
│   ├── ingestion.py
│   ├── main.py
│   └── retrieval.py
├── evaluation/
│   └── evaluate.py
├── policies/
│   └── 10 policy Markdown files
├── tests/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── results.csv
```

## 4. Setup Instructions

### Requirements

- Python 3.13.14
- Git
- A Google Gemini API key

### Clone the repository

```bash
git clone <https://github.com/muhammadmashud2016-source/My-Project.git>
cd company-policy-qa-assistant
```

### Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```powershell
pip install -r requirements.txt
```

### Configure the API key

Create a `.env` file in the project root:

```text
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your own API key. Do not commit `.env` to Git.

## 5. Running the Application

Start the API:

```powershell
uvicorn app.main:app --reload --port 8000
```

The service runs at:

`http://127.0.0.1:8000`

Check the health endpoint:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

### Ask a question

Send a POST request to `/ask`:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/ask" `
  -Method Post `
  -ContentType "application/json" `
  -Body '{"question":"How many days of annual leave do I get after my probation ends?"}'
```

The response contains the original question, an `answered` flag, an answer, and citations.

## 6. Design Choices

### Document ingestion and chunking

The application loads the supplied Markdown policy documents and splits them using their numbered second-level headings. Each section becomes a separate chunk containing its document ID, section number, and text.

This approach keeps related policy information together and allows citations to identify the original document and section.

The current policy collection produces 48 chunks.

### Embeddings

The application uses `all-MiniLM-L6-v2` to convert policy chunks and user questions into numerical vectors.

The model produces 384-dimensional embeddings. These allow semantically similar questions and policy sections to be matched even when they do not use exactly the same words.

### Retrieval

The application calculates cosine similarity between the question embedding and policy chunk embeddings.

The 10 highest-scoring chunks (`top_k=10`) are passed to the generation stage as evidence.

The embeddings are held in memory rather than stored in a separate vector database. This keeps the implementation simple for the supplied policy collection.

### Answer generation and citations

Google Gemini (`gemini-3.5-flash-lite`) generates answers using the retrieved policy evidence.

The application requires structured JSON output. It validates the evidence references and builds citations using exact quotes from the original policy chunks.

This helps ensure that citations point to real source text rather than invented quotations.

### Refusal strategy

The assistant is instructed to answer only when the supplied policy evidence supports an answer.

If the documents do not contain the requested information, it returns:

- `answered: false`
- A short explanation that the supplied policies do not cover the question
- An empty citations array

It must not guess or invent company policy.

## 7. Evaluation

The evaluation script sends all 15 supplied test questions to the running API and saves the results to `results.csv`.

### Evaluation results

| Outcome | Count |
|---|---:|
| Correct answers | 12 |
| Correct refusals | 3 |
| Failures | 0 |
| **Total questions** | **15** |

**Overall result: 15/15 questions handled correctly (100%).**

The 12 answerable questions were answered correctly, and the assistant correctly refused the 3 questions not covered by the supplied policies.

### Run the evaluation

Keep the API server running in one terminal. Open a second terminal, activate the virtual environment, and run:

```powershell
python evaluation/evaluate.py
```

The script generates `results.csv` containing the question, answer, citations, outcome, and notes.

## 8. Limitations and Possible Improvements

- The application depends on the availability of the external Gemini API. A temporary Gemini 503 service-unavailable response occurred during development, demonstrating that external model availability can affect requests.
- The current in-memory vector storage must be rebuilt when the application starts.
- Retrieving the top 10 chunks can include some less relevant sections.
- The evaluation covers only the 15 supplied questions; performance on a larger set of real employee questions has not yet been established.
- The evaluation script uses automated checks, so additional manual review is useful when expanding the test set.

Possible improvements include retry handling for temporary model-provider errors, a persistent vector database, more comprehensive evaluation questions, and improved retrieval ranking.

## 9. Security

The Gemini API key is stored in a local `.env` file and should not be committed to the repository. The `.env.example` file provides a placeholder for configuration.

All supplied company policy documents are fictional assessment materials.