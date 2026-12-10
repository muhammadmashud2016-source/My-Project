
import numpy as np
from app.embeddings import create_embeddings


def retrieve_relevant_chunks(question, chunks, chunk_embeddings, top_k=3):
    """
    Find the policy chunks most relevant to the employee's question.
    """

    # Convert the employee's question into a vector
    question_embedding = create_embeddings([question])[0]

    # Compare the question with every policy chunk
    similarity_scores = np.dot(chunk_embeddings, question_embedding)

    # Get the positions of the top matching chunks
    best_indices = np.argsort(similarity_scores)[::-1][:top_k]

    # Return the matching chunks and their similarity scores
    results = []

    for index in best_indices:
        result = chunks[index].copy()
        result["score"] = float(similarity_scores[index])
        results.append(result)

    return results
