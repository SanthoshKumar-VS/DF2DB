from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ActivityNode(BaseModel):
    name: str
    type: str
    depends_on: List[str] = Field(default_factory=list)
    source: Optional[str] = None
    destination: Optional[str] = None
    expression: Optional[str] = None
    inputs: List[str] = Field(default_factory=list)
    outputs: List[str] = Field(default_factory=list)
    variable_name: Optional[str] = None
    variable_value: Optional[Any] = None
    children_true: List["ActivityNode"] = Field(default_factory=list)
    children_false: List["ActivityNode"] = Field(default_factory=list)
    raw: Dict[str, Any] = Field(default_factory=dict)


class ParsedPipeline(BaseModel):
    pipeline_name: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    variables: Dict[str, Any] = Field(default_factory=dict)
    activities: List[ActivityNode] = Field(default_factory=list)
    linked_services: List[str] = Field(default_factory=list)
    datasets: List[str] = Field(default_factory=list)


ActivityNode.model_rebuild()
