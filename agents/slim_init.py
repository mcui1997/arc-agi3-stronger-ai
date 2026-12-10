"""Slim replacement for ARC-AGI-3-Agents/agents/__init__.py.

The upstream __init__ imports every agent template, and some of them break
against current library versions (e.g. langgraph_thinking uses the removed
PIL.ImageDraw.Coords). We only need the base Agent, the runner plumbing, the
random agent, and our HypothesisAgent, so we import just those. The broken,
unused templates are never loaded.
"""
from typing import Type, cast

from dotenv import load_dotenv

from .agent import Agent, Playback
from .recorder import Recorder
from .swarm import Swarm
from .templates.random_agent import Random
from .templates.arc_hypothesis_agent import HypothesisAgent, RandomBaseline

load_dotenv()

AVAILABLE_AGENTS: dict[str, Type[Agent]] = {
    cls.__name__.lower(): cast(Type[Agent], cls)
    for cls in Agent.__subclasses__()
    if cls.__name__ != "Playback"
}

# RandomBaseline subclasses HypothesisAgent (not Agent directly), so register it
AVAILABLE_AGENTS["randombaseline"] = cast(Type[Agent], RandomBaseline)

for rec in Recorder.list():
    AVAILABLE_AGENTS[rec] = Playback

__all__ = [
    "Swarm",
    "Random",
    "HypothesisAgent",
    "RandomBaseline",
    "Agent",
    "Recorder",
    "Playback",
    "AVAILABLE_AGENTS",
]
