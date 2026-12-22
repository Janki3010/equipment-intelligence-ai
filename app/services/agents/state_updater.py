from app.schemas.agent_state_schema import (
    AgentDecision,
    AgentState,
)
from app.schemas.search_agent_schema import SearchAgentResponse

class StateUpdater:

    @staticmethod
    def update_decision(
        state: AgentState,
        decision: AgentDecision,
    ) -> AgentState:

        state.needs_search = decision.needs_search
        state.decision_reason = decision.reason
        state.normalized_question = decision.normalized_question
        state.status = "decided"

        return state

    @staticmethod
    def update_search(
        state: AgentState,
        search_result: SearchAgentResponse,
    ) -> AgentState:

        state.knowledge_notes = search_result.knowledge_notes
        state.search_count = search_result.search_count
        state.web_search_used = search_result.web_search_used
        state.pdf_relevant = search_result.pdf_relevant

        state.sources = [
            source.model_dump()
            for source in search_result.sources
        ]

        state.status = "completed"

        return state

    @staticmethod
    def update_answer(
        state: AgentState,
        answer: str,
    ) -> AgentState:

        state.final_answer = answer
        state.status = "completed"

        return state