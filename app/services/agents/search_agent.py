import json
import logging
from typing import Any

from app.clients.web_search_client import WebSearchClient
from app.schemas.search_agent_schema import (
    KnowledgeSource,
    SearchAgentResponse,
)
from app.services.llm.llm_factory import get_llm_provider

logger = logging.getLogger(__name__)

MAX_SEARCHES = 3
PDF_SEARCH_LIMIT = 5
WEB_SEARCH_LIMIT = 5
PDF_RELEVANCE_THRESHOLD = 50


class SearchAgent:
    def __init__(
        self,
        search_service,
        web_search_client: WebSearchClient | None = None,
    ):
        self.search_service = search_service
        self.web_search_client = (
            web_search_client or WebSearchClient()
        )

    @staticmethod
    def _get_value(item: Any, key: str, default=None):
        if isinstance(item, dict):
            return item.get(key, default)

        return getattr(item, key, default)

    def _normalize_pdf_result(self, item: Any) -> dict:
        """
        Normalize the existing SearchService result.

        Adjust these field names if your repository returns
        a different structure.
        """

        page = self._get_value(item, "page", item)
        document = self._get_value(page, "document", None)

        return {
            "content": (
                self._get_value(item, "highlight")
                or self._get_value(item, "snippet")
                or self._get_value(page, "extracted_text")
                or self._get_value(item, "extracted_text")
                or ""
            ),
            "title": (
                self._get_value(document, "filename")
                or self._get_value(item, "filename")
                or "Internal PDF"
            ),
            "page_number": (
                self._get_value(page, "page_number")
                or self._get_value(item, "page_number")
            ),
            "document_id": (
                self._get_value(page, "document_id")
                or self._get_value(item, "document_id")
            ),
        }

    @staticmethod
    def _parse_json(text: str) -> dict:
        """
        Parse JSON returned by an LLM, including fenced JSON.
        """

        cleaned = text.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.replace("```json", "", 1)
            cleaned = cleaned.replace("```", "").strip()

        start = cleaned.find("{")
        end = cleaned.rfind("}")

        if start == -1 or end == -1:
            raise ValueError("LLM did not return valid JSON")

        return json.loads(cleaned[start:end + 1])

    async def _evaluate_relevance(
        self,
        llm,
        question: str,
        results: list[dict],
    ) -> dict:

        if not results:
            return {
                "relevant": False,
                "score": 0,
                "reason": "No search results found.",
            }

        evidence = "\n\n".join(
            f"Result {index + 1}:\n{item['content'][:1500]}"
            for index, item in enumerate(results)
        )

        system_prompt = """
        You are a search relevance evaluator.
        
        Evaluate whether the supplied search results contain
        useful factual information for answering the user's question.
        
        Return ONLY valid JSON:
        
        {
            "relevant": true,
            "score": 75,
            "reason": "Short explanation"
        }
        
        Rules:
        - score must be an integer between 0 and 100.
        - relevant must be true only when the evidence directly
          helps answer the question.
        - Do not assume facts that are not in the evidence.
        - A result that merely mentions the same subject is not
          necessarily relevant.
        """

        user_prompt = f"""
        User question:
        {question}
        
        Search results:
        {evidence}
        """

        response = await llm.generate(
            system_prompt,
            user_prompt,
        )

        try:
            data = self._parse_json(response)

            score = int(data.get("score", 0))
            score = max(0, min(score, 100))

            return {
                "relevant": (
                    bool(data.get("relevant"))
                    and score >= PDF_RELEVANCE_THRESHOLD
                ),
                "score": score,
                "reason": str(data.get("reason", "")),
            }

        except (ValueError, TypeError, json.JSONDecodeError):
            logger.warning("Could not parse relevance evaluation")
            return {
                "relevant": False,
                "score": 0,
                "reason": "Relevance evaluation failed.",
            }

    async def _refine_web_query(
        self,
        llm,
        question: str,
        previous_results: list[dict],
    ) -> str:

        summaries = "\n".join(
            f"- {item.get('title')}: "
            f"{(item.get('content') or '')[:300]}"
            for item in previous_results[:3]
        )

        system_prompt = """
        You create focused web search queries.
        
        Return only one concise search query.
        Do not provide explanations or additional text.
        """

        user_prompt = f"""
        Original question:
        {question}
        
        Previous web results:
        {summaries}
        
        Create a refined query that can find useful information
        missing from the previous results.
        """

        response = await llm.generate(
            system_prompt,
            user_prompt,
        )

        query = response.strip().strip('"').strip("'")

        return query[:300] or question

    async def run(
        self,
        question: str,
        equipment_id: int | None = None,
        provider: str = "openai",
    ) -> SearchAgentResponse:
        llm = get_llm_provider(provider)

        search_count = 0
        sources: list[KnowledgeSource] = []
        pdf_results: list[dict] = []
        web_results: list[dict] = []

        search_count += 1

        raw_pdf_results = self.search_service.search_documents(
            query=question,
            limit=PDF_SEARCH_LIMIT,
            equipment_id=equipment_id,
        )

        pdf_results = [
            self._normalize_pdf_result(item)
            for item in raw_pdf_results
        ]

        pdf_results = [
            item for item in pdf_results
            if item["content"]
        ]

        pdf_evaluation = await self._evaluate_relevance(
            llm=llm,
            question=question,
            results=pdf_results,
        )

        for item in pdf_results:
            sources.append(
                KnowledgeSource(
                    source_type="pdf",
                    title=item["title"],
                    reference=str(item["document_id"])
                    if item["document_id"] is not None
                    else None,
                    page_number=item["page_number"],
                )
            )

        if pdf_evaluation["relevant"]:
            notes = self._build_knowledge_notes(
                pdf_results=pdf_results,
                web_results=[],
            )
            print(f"PDF notes:\n{notes}")

            return SearchAgentResponse(
                question=question,
                knowledge_notes=notes,
                pdf_relevant=True,
                web_search_used=False,
                search_count=search_count,
                sources=sources,
            )


        web_search_used = False

        try:
            search_count += 1

            web_results = await self.web_search_client.search(
                query=question,
                max_results=WEB_SEARCH_LIMIT,
            )
            print(f"web search results:\n{web_results}")

            web_search_used = True

        except Exception:
            logger.exception("First web search failed")

            return SearchAgentResponse(
                question=question,
                knowledge_notes=self._build_knowledge_notes(
                    pdf_results,
                    [],
                ),
                pdf_relevant=False,
                web_search_used=web_search_used,
                search_count=search_count,
                sources=sources,
            )

        web_evaluation = await self._evaluate_relevance(
            llm=llm,
            question=question,
            results=web_results,
        )

        for item in web_results:
            sources.append(
                KnowledgeSource(
                    source_type="web",
                    title=item.get("title"),
                    reference=item.get("url"),
                )
            )

        if (
            not web_evaluation["relevant"]
            and search_count < MAX_SEARCHES
        ):
            try:
                refined_query = await self._refine_web_query(
                    llm=llm,
                    question=question,
                    previous_results=web_results,
                )

                search_count += 1

                refined_results = await self.web_search_client.search(
                    query=refined_query,
                    max_results=WEB_SEARCH_LIMIT,
                )

                web_results.extend(refined_results)

                for item in refined_results:
                    sources.append(
                        KnowledgeSource(
                            source_type="web",
                            title=item.get("title"),
                            reference=item.get("url"),
                        )
                    )

            except Exception:
                logger.exception("Refined web search failed")

        notes = self._build_knowledge_notes(
            pdf_results=pdf_results,
            web_results=web_results,
        )

        return SearchAgentResponse(
            question=question,
            knowledge_notes=notes,
            pdf_relevant=pdf_evaluation["relevant"],
            web_search_used=bool(web_results),
            search_count=search_count,
            sources=sources,
        )

    @staticmethod
    def _build_knowledge_notes(
        pdf_results: list[dict],
        web_results: list[dict],
    ) -> str:

        sections = []

        if pdf_results:
            sections.append("INTERNAL PDF KNOWLEDGE:")

            for index, item in enumerate(pdf_results, start=1):
                sections.append(
                    f"""
                    [PDF {index}]
                    Document: {item['title']}
                    Page: {item['page_number']}
                    Content:
                    {item['content'][:2000]}
                    """
                )

        if web_results:
            sections.append("\nEXTERNAL WEB KNOWLEDGE:")

            for index, item in enumerate(web_results, start=1):
                sections.append(
                    f"""
                    [WEB {index}]
                    Title: {item.get('title')}
                    URL: {item.get('url')}
                    Content:
                    {(item.get('content') or '')[:1500]}
                    """
                )

        if not sections:
            return "No relevant knowledge was found."

        sections.append(
            """
            IMPORTANT:
            - Treat these notes as retrieved evidence, not verified truth.
            - Preserve source references.
            - Do not invent missing technical details.
            - Distinguish internal PDF evidence from external web information.
            """
        )

        return "\n".join(sections)