# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

레토르트 멸균 최적화 ML (Retort Sterilization Optimization ML) — an AI/ML project for AmorePacific's smart factory initiative in partnership with 두손푸드 (Two Hands Food). The goal is to optimize retort sterilization process parameters using machine learning to improve quality consistency and reduce energy consumption.

No source code exists yet. The project is in the planning/requirements phase. Reference documents:
- `레토르트_멸균최적화_ML_기획서.docx` — ML project planning spec (Korean)
- `3. [사업계획서] 제조AI특화 스마트공장 사업계획서_두손푸드_20260423_v0.95.pdf` — Smart factory business plan

## Intended Stack

Python-based ML pipeline (scikit-learn / XGBoost / PyTorch), targeting sterilization process parameter optimization. When implementing:

- Use `pyproject.toml` for dependency management (not `requirements.txt`)
- Structure: `src/` for source, `notebooks/` for EDA, `data/` for datasets, `tests/` for unit tests
- Follow the bkit Dynamic level PDCA workflow (Plan → Design → Do → Check → Act)

## Development Workflow

This project uses the **bkit** framework with PDCA cycle management:
- Start new features with `/pdca plan {feature}`
- After implementation, run gap analysis with `/pdca analyze {feature}`
- PDCA status is tracked in `docs/.pdca-status.json`
