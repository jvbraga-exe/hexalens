def get_document_status(document_id: int) -> str:
    """Consulta o status de processamento de um documento pelo ID."""

    documents = {
        1: "READY",
        2: "PROCESSING",
        3: "FAILED"
    }

    return documents.get(document_id, "NOT_FOUND")
