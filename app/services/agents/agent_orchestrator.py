import logging

from app.schemas.agent_state_schema import AgentState
from app.services.agents.question_decider import QuestionDecider
from app.services.agents.state_updater import StateUpdater
from app.services.agents.stop_evaluator import StopEvaluator
from app.services.agents.writer_agent import WriterAgent

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    def __init__(self,search_agent,):
        self.search_agent = search_agent
        self.question_decider = QuestionDecider()
        self.state_updater = StateUpdater()
        self.stop_evaluator = StopEvaluator()
        self.writer_agent = WriterAgent()

    async def run(
        self,
        question: str,
        conversation_context: str,
        equipment_id: int | None = None,
        provider: str = "openai",
    ) -> AgentState:

        state = AgentState(
            question=question,
            conversation_context=conversation_context,
            equipment_id=equipment_id,
            provider=provider,
        )

        try:
            decision = await self.question_decider.decide(
                question=question,
                conversation_context=conversation_context,
                provider=provider,
            )

            state = self.state_updater.update_decision(
                state=state,
                decision=decision,
            )

            if not self.stop_evaluator.should_stop(state):
                state.status = "searching"

                search_result = await self.search_agent.run(
                    question=state.normalized_question or question,
                    equipment_id=equipment_id,
                    provider=provider,
                )
                state = self.state_updater.update_search(
                    state=state,
                    search_result=search_result,
                )

            answer = await self.writer_agent.write(state)

            state = self.state_updater.update_answer(
                state=state,
                answer=answer,
            )

            return state

        except Exception as exc:
            logger.exception("Agent orchestration failed")
            state.status = "failed"
            state.error = str(exc)
            raise