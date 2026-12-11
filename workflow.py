from langgraph.graph import StateGraph, START, END
from state import State
from node import (
    categorize_experience,
    assess_skill,
    recruiter_review,
)


graph = StateGraph(State)
graph.add_node("experience_analysis", categorize_experience)
graph.add_node("skill_analysis", assess_skill)
graph.add_node("human_review", recruiter_review)
graph.add_edge(START, "experience_analysis")
graph.add_edge("experience_analysis", "skill_analysis")
graph.add_edge("skill_analysis", "human_review")
graph.add_edge("human_review", END)

app = graph.compile()
