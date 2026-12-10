
from pathlib import Path
import re


PROJECT_ROOT = Path(__file__).resolve().parent.parent
POLICIES_DIR = PROJECT_ROOT / "policies"


def load_policies():
    documents = []

    for file_path in sorted(POLICIES_DIR.glob("*.md")):
        text = file_path.read_text(encoding="utf-8")

        documents.append({
            "doc_id": file_path.stem,
            "text": text
        })

    return documents


def chunk_documents(documents):
    chunks = []

    for document in documents:
        # Find headings such as: ## 1. Purpose
        pattern = r"^## (\d+)\. (.+)$"

        matches = list(re.finditer(pattern, document["text"], re.MULTILINE))

        for index, match in enumerate(matches):
            start = match.start()

            if index + 1 < len(matches):
                end = matches[index + 1].start()
            else:
                end = len(document["text"])

            section_text = document["text"][start:end].strip()

            chunks.append({
                "doc_id": document["doc_id"],
                "section": match.group(1),
                "text": section_text
            })

    return chunks
