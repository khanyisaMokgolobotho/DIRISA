from app.services.knowledge import KnowledgeService
from app.services.providers.llm import LanguageModelClient


class ChatService:
    def __init__(self, knowledge_service: KnowledgeService, llm_client: LanguageModelClient) -> None:
        self.knowledge_service = knowledge_service
        self.llm_client = llm_client

    async def ask(self, question: str, top_k: int) -> dict[str, str | list[str]]:
        context, sources = self.knowledge_service.retrieve_context(question, top_k)
        prompt = (
            "You are a DIRISA support assistant.\n\n"
            "Answer the user using the context below. If the answer is not in context, say so.\n\n"
            f"Context:\n{context}\n\n"
            f"Question:\n{question}\n"
        )
        answer = await self.llm_client.ask(prompt)
        return {"answer": answer, "sources": sources, "context": context}
