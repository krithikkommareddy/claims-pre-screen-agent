# Claims Pre-Screen Agent

This project is my capstone for the **Agents Intensive - Capstone Project** on Kaggle.

## What this agent does

- Takes a **claim JSON** (usually generated from a UI).
- Runs **two layers** of checks:
  1. **Standard validation** (coding & structural rules that apply to all payers).
  2. **Plan-specific validation** (rules that depend on payer/plan behaviour and denial patterns).
- Returns:
  - A structured result (pass/fail for standard & plan checks, with issues listed).
  - A **natural-language suggestion** to help coders improve the claim before submission.

The goal is to help reduce **avoidable denials** and give users clear guidance on how to fix a claim.

## Project structure

```text
claims-pre-screen-agent/
  app/    - agent logic, tools, configuration
  data/   - example claim JSONs and any supporting lookup data
  eval/   - tests and evaluation scenarios (pytest, etc.)
