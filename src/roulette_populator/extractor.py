"""Utilities for topic extraction with LangGraph and Gemini."""

from __future__ import annotations

from typing import Any, TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, StateGraph

from roulette_populator.config import AppConfig
from roulette_populator.models import TopicCandidate, TopicsPayload


class ExtractionState(TypedDict):
    """State container for LangGraph extraction flow."""

    text: str
    candidates: list[TopicCandidate]


SYSTEM_PROMPT = (
    "Extract topic items from unstructured text. "
    "Return JSON that matches the schema: {topics: [{name: string, link: string|null}]}. "
    "each like is one topic item. the topic name is in the following format: 79, Kapil, Clapping, Cup and should be treated as a single string for the topic name."
    "If no link is present, set link to null. "
    "Return only the JSON object, no extra text."
)


class ExtractionError(RuntimeError):
    """Raised when the model output cannot be parsed."""


def _extract_node(config: AppConfig, text: str) -> list[TopicCandidate]:
    """Call the Gemini model to extract topic candidates.

    Args:
        config: Application configuration.
        text: Input text to analyze.

    Returns:
        List of topic candidates.

    Raises:
        ExtractionError: If structured output cannot be validated.
    """

    model = ChatGoogleGenerativeAI(
        model=config.gemini_model,
        api_key=config.gemini_api_key,
        temperature=0.2,
    )

    structured_model = model.with_structured_output(TopicsPayload)

    result = structured_model.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=text),
        ]
    )

    try:
        payload = result if isinstance(result, TopicsPayload) else TopicsPayload.model_validate(result)
    except Exception as exc:  # noqa: BLE001
        raise ExtractionError("Structured output validation failed.") from exc

    return payload.topics


def build_extraction_graph(config: AppConfig) -> StateGraph:
    """Construct the LangGraph flow for topic extraction.

    Args:
        config: Application configuration.

    Returns:
        A compiled LangGraph graph instance.
    """

    graph: StateGraph = StateGraph(ExtractionState)

    def extractor(state: ExtractionState) -> dict[str, Any]:
        candidates = _extract_node(config, state["text"])
        return {"candidates": candidates}

    graph.add_node("extract", extractor)
    graph.set_entry_point("extract")
    graph.add_edge("extract", END)

    return graph.compile()


def extract_topics(text: str, config: AppConfig) -> list[TopicCandidate]:
    """Extract topic candidates from text using the LangGraph pipeline.

    Args:
        text: Input text containing topics and noise.
        config: Application configuration.

    Returns:
        List of topic candidates.
    """

    graph = build_extraction_graph(config)
    result: ExtractionState = graph.invoke({"text": text, "candidates": []})
    return result["candidates"]
