
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from app.ingestion import load_policies, chunk_documents
from app.embeddings import create_embeddings
from app.retrieval import retrieve_relevant_chunks
from app.generation import generate_answer


app = FastAPI(title="Company Policy Q&A Assistant")


# Define the format of incoming questions
class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value):
        if not value.strip():
            raise ValueError("Question cannot be empty")
        return value


# Load and prepare the policies when the application starts
documents = load_policies()
chunks = chunk_documents(documents)

chunk_embeddings = create_embeddings(
    [chunk["text"] for chunk in chunks]
)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"error": "Question must be a non-empty string of at most 1000 characters"}
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(request: AskRequest):
    try:
        # Find the most relevant policy sections
        results = retrieve_relevant_chunks(
            request.question,
            chunks,
            chunk_embeddings,
            top_k=10
        )

        # Generate the answer and citations
        result = generate_answer(request.question, results)

        return {
            "question": request.question,
            "answered": result["answered"],
            "answer": result["answer"],
            "citations": result["citations"]
        }

    except Exception as error:
        print(f"Error while answering question: {error}")

        return JSONResponse(
            status_code=500,
            content={"error": "Internal server error"}
        )
