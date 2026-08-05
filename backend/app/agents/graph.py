from typing import Any, Dict, TypedDict

from langgraph.graph import END, StateGraph

from app.agents.documentation_agent import DocumentationAgent
from app.agents.json_reader import JsonReaderAgent
from app.agents.pipeline_analyzer import PipelineAnalyzerAgent
from app.agents.pyspark_generator import PySparkGeneratorAgent
from app.models.pipeline import ParsedPipeline


class PipelineState(TypedDict, total=False):
    pipeline_json: Dict[str, Any]
    parsed: ParsedPipeline
    analysis: Dict[str, Any]
    generated: Dict[str, Any]
    documentation: Dict[str, Any]


json_reader_agent = JsonReaderAgent()
analyzer_agent = PipelineAnalyzerAgent()
generator_agent = PySparkGeneratorAgent()
documentation_agent = DocumentationAgent()


def json_reader_node(state: PipelineState) -> PipelineState:
    parsed = json_reader_agent.run(state["pipeline_json"])
    return {"parsed": parsed}


def analyzer_node(state: PipelineState) -> PipelineState:
    analysis = analyzer_agent.run(state["parsed"])
    return {"analysis": analysis}


def generator_node(state: PipelineState) -> PipelineState:
    generated = generator_agent.run(state["parsed"])
    return {"generated": generated}


def documentation_node(state: PipelineState) -> PipelineState:
    documentation = documentation_agent.run(state["analysis"])
    return {"documentation": documentation}


def build_graph():
    workflow = StateGraph(PipelineState)

    workflow.add_node("json_reader", json_reader_node)
    workflow.add_node("analyzer", analyzer_node)
    workflow.add_node("generator", generator_node)
    workflow.add_node("documentation", documentation_node)

    workflow.set_entry_point("json_reader")
    workflow.add_edge("json_reader", "analyzer")
    workflow.add_edge("analyzer", "generator")
    workflow.add_edge("generator", "documentation")
    workflow.add_edge("documentation", END)

    return workflow.compile()