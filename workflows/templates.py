"""Pre-built workflow templates."""

from __future__ import annotations

from typing import Any


class WorkflowTemplates:
    """
    Collection of pre-built workflow templates.
    
    Templates:
    - research_and_write: Research a topic, then write a report
    - code_review: Generate code, review it, then execute tests
    - data_pipeline: Collect, process, analyze, and visualize data
    - brainstorm: Multi-agent ideation and evaluation
    """

    @staticmethod
    def research_and_write(topic: str) -> dict[str, Any]:
        """Research a topic and write a comprehensive report."""
        return {
            "name": f"Research & Write: {topic[:50]}",
            "description": "Research agent gathers information, then writer creates a report",
            "tasks": [
                {
                    "title": "Research Phase",
                    "description": f"Research the following topic comprehensively: {topic}",
                    "priority": 10,
                },
                {
                    "title": "Analysis Phase",
                    "description": f"Analyze and synthesize research findings about: {topic}",
                    "dependencies": [],  # Will be filled with research task ID
                    "priority": 8,
                },
                {
                    "title": "Writing Phase",
                    "description": f"Write a comprehensive report based on the analysis of: {topic}",
                    "dependencies": [],
                    "priority": 6,
                },
                {
                    "title": "Review Phase",
                    "description": "Review the report for accuracy, completeness, and readability",
                    "dependencies": [],
                    "priority": 4,
                },
            ]
        }

    @staticmethod
    def code_review(code_description: str) -> dict[str, Any]:
        """Generate code, review it, and run tests."""
        return {
            "name": f"Code Review Pipeline: {code_description[:50]}",
            "description": "Full code lifecycle: generate, review, test, deploy",
            "tasks": [
                {
                    "title": "Code Generation",
                    "description": f"Write production-quality code for: {code_description}",
                    "priority": 10,
                },
                {
                    "title": "Code Review",
                    "description": "Review the generated code for bugs, security, and style",
                    "priority": 8,
                },
                {
                    "title": "Test Generation",
                    "description": "Generate comprehensive unit tests for the code",
                    "priority": 6,
                },
                {
                    "title": "Test Execution",
                    "description": "Run all tests and validate results",
                    "priority": 4,
                },
            ]
        }

    @staticmethod
    def brainstorm(topic: str) -> dict[str, Any]:
        """Multi-agent brainstorming and evaluation."""
        return {
            "name": f"Brainstorm: {topic[:50]}",
            "description": "Multiple agents brainstorm ideas, then evaluate and rank them",
            "tasks": [
                {
                    "title": "Ideation Round 1",
                    "description": f"Generate creative ideas for: {topic}",
                    "priority": 10,
                },
                {
                    "title": "Ideation Round 2",
                    "description": f"Generate more ideas building on previous findings for: {topic}",
                    "priority": 8,
                },
                {
                    "title": "Evaluation",
                    "description": "Evaluate all ideas based on feasibility, impact, and novelty",
                    "priority": 6,
                },
                {
                    "title": "Final Report",
                    "description": "Create a ranked list of top ideas with implementation plans",
                    "priority": 4,
                },
            ]
        }

    @staticmethod
    def get_all() -> dict[str, Any]:
        """Get all available templates."""
        return {
            "research_and_write": WorkflowTemplates.research_and_write,
            "code_review": WorkflowTemplates.code_review,
            "brainstorm": WorkflowTemplates.brainstorm,
        }
