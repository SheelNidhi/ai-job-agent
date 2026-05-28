# AI Job Application Agent

Automatically scrapes, filters, and applies to jobs on your behalf using LLMs + browser automation.

## Features
- Scrapes LinkedIn, Indeed, Naukri, Glassdoor
- LLM scores each job match (0–100) against your profile
- Tailors resume + generates cover letter per job
- Fills application forms automatically via Playwright
- Creates accounts on new job sites if needed
- Notifies you via email / Telegram after each application
- Runs locally (Docker) or on AWS (ECS Fargate + EventBridge)

## Quick start
See [docs/SETUP.md](docs/SETUP.md) for full instructions.

## Architecture
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for system design.
