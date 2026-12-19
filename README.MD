# AI Research Assistant Team

A multi-agent report generator built with plain Python. Agents (Planner, Researcher, Writer, Fact-Checker, Reviewer) collaborate to produce a sourced report on any topic.

## Branch Workflow
main        ← stable, tagged at each milestone (v0.1, v0.2, ...)
 └─ develop ← integration branch
     ├─ feature/llm-client
     ├─ feature/writer-agent
     └─ feature/run-logging ...

## Setup
1. `python -m venv .venv` and activate it
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your Gemini API key
4. `pytest` to verify the setup

## Status
Work in progress. See the commit history for build order.