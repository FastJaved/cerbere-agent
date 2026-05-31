from langchain_core.tools import tool


def make_rag_tools(retriever=None) -> list:

    @tool
    async def search_compliance_documents(query: str, top_k: int = 5) -> list[dict]:
        """
        Search uploaded compliance and policy documents using semantic similarity.

        Use this when the user asks what a policy or regulation says, or has questions
        about audit rules, regulatory obligations, or internal IT policies.
        Do NOT use this for live infrastructure data.

        Args:
            query: The question or topic to search for in the documents.
            top_k: Number of document chunks to retrieve.
        """
        if retriever is None:
            return [{"error": "No documents indexed. Upload a policy document first."}]
        return await retriever.retrieve(query, top_k=top_k)

    return [search_compliance_documents]
