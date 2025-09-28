from typing import Annotated, Literal, TypedDict

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AnyMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages
from langgraph.graph.state import CompiledStateGraph, StateGraph
from langgraph.types import Command, interrupt

from src.chains.hearing_chain import Hearing, HearingChain
from src.utils.logger import get_logger


class ResearchAgentInputState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


class ResearchAgentPrivateState(TypedDict):
    hearing: Hearing


class ResearchAgentOutputState(TypedDict):
    final_output: str


class ResearchAgentState(
    ResearchAgentInputState, ResearchAgentPrivateState, ResearchAgentOutputState
):
    pass


class ResearchAgent:
    def __init__(self, llm: BaseChatModel, fast_llm: BaseChatModel):
        self.llm = llm
        self.fast_llm = fast_llm
        self.logger = get_logger(__name__)

        self.logger.info("🤖 Initializing ResearchAgent", llm_type=type(llm).__name__)
        self.user_hearing = HearingChain(llm)
        self.logger.debug("✅ ResearchAgent initialization completed")

    def _create_graph(self) -> CompiledStateGraph:
        self.logger.info("🔧 Creating ResearchAgent workflow graph")

        workflow = StateGraph(
            state_schema=ResearchAgentState,
            input_schema=ResearchAgentInputState,
            output_schema=ResearchAgentOutputState,
        )

        workflow.add_node("user_hearing", self.user_hearing)
        workflow.add_node("human_feedback", self._human_feedback)
        # goal_setting
        # search_quotepapers
        # decompose_query
        # call_paper_reading_agents
        # evaluate_task
        # generate_report

        workflow.set_entry_point("user_hearing")

        self.logger.debug("📊 Workflow graph created with entry point: user_hearing")
        compiled_graph = workflow.compile(checkpointer=MemorySaver())
        self.logger.info("✅ Workflow graph compiled successfully")

        return compiled_graph

    def _human_feedback(
        self, state: ResearchAgentState
    ) -> Command[Literal["user_hearing"]]:
        last_message = state["messages"][-1]
        human_feedback = interrupt(last_message.content)
        if human_feedback is None:
            human_feedback = "そのままの条件で検索し、調査してください。"

        return Command(
            goto="user_hearing",
            update={"messages": [{"role": "human", "content": human_feedback}]},
        )
