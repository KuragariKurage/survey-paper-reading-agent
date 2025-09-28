from datetime import datetime
from typing import Literal

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.types import Command
from pydantic import BaseModel, Field

from src.chains.prompts.hearing_prompt import HEARING_SYSTEM_PROMPT
from src.utils.logger import get_logger, log_error_with_context


class Hearing(BaseModel):
    is_human_feedback_needed: bool = Field(
        default=False, description="ユーザに追加で質問する必要があるかどうか"
    )
    additional_question: str = Field(
        default="", description="ユーザに追加で質問する内容"
    )


class HearingChain:
    def __init__(self, llm: BaseChatModel) -> None:
        self.llm = llm
        self.current_date = datetime.now().strftime("%Y-%m-%d")
        self.logger = get_logger(__name__)

    def run(self, messages: list[BaseMessage]) -> Hearing:
        self.logger.info("🎧 Starting hearing chain", message_count=len(messages))

        try:
            prompt = ChatPromptTemplate.from_template(HEARING_SYSTEM_PROMPT)

            chain = prompt | self.llm.with_structured_output(
                Hearing, method="function_calling"
            )

            self.logger.debug("📋 Invoking LLM for hearing analysis")
            hearing = chain.invoke(
                {
                    "conversation_history": self._format_messages(messages),
                    "current_date": self.current_date,
                }
            )

            self.logger.info(
                "✅ Hearing analysis completed",
                needs_feedback=hearing.is_human_feedback_needed,
                has_question=bool(hearing.additional_question)
            )

        except Exception as e:
            log_error_with_context(
                e,
                {
                    "message_count": len(messages),
                    "current_date": self.current_date,
                    "chain_type": "hearing"
                }
            )
            raise RuntimeError(f"Hearing chain failed: {e}")

        return hearing

    def __call__(
        self, state: dict
    ) -> Command[Literal["human_feedback", "goal_setting"]]:
        messages = state.get("messages", [])
        hearing = self.run(messages)
        message = []

        if hearing.is_human_feedback_needed:
            message = [{"role": "assistant", "content": hearing.additional_question}]
            self.logger.info("🤔 Human feedback required", question=hearing.additional_question)

        next_node = (
            "human_feedback" if hearing.is_human_feedback_needed else "goal_setting"
        )

        self.logger.info(f"🚀 Routing to next node: {next_node}")

        return Command(goto=next_node, update={"hearing": hearing, "messages": message})

    def _format_messages(self, messages: list[BaseMessage]) -> str:
        return "\n".join([f"{message.type}: {message.content}" for message in messages])
