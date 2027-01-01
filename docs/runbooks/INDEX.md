# Runbooks Index

This index organizes all runbooks by use case to help you find the right guidance quickly.

## Getting Started

- **[Starter Adoption](starter-adoption.md)** - Choose your adoption mode and rollout strategy
- **[Adopting Existing .github](adopting-existing-github.md)** - Migrate from an existing .github directory
- **[Starter Composition](starter-composition.md)** - Understand what's included and how modules fit together

## Day-to-Day Development

- **[Agentic Development Workflow](agentic-dev.md)** - Standard workflow for AI-assisted development
- **[Skills](skills.md)** - How to use and create workflow skills
- **[Memory Strategy](memory-strategy.md)** - Manage agent memory across sessions
- **[Static Prototypes](static-prototypes.md)** - Fast throwaway HTML + Bootstrap + HTMX mockups for presentations
- **[Game Development](game-dev.md)** - Browser game conventions, performance budgets, asset pipelines, and the client-trust boundary

## Security & Guardrails

- **[Hooks](hooks.md)** - Configure and use hook-based guardrails
- **[MCP Servers](mcp-servers.md)** - Safe integration of Model Context Protocol servers

## Advanced Workflows

- **[Approval-Gated Handoffs](approval-gated-handoffs.md)** - Implement approval workflows between agents
- **[Supervisor Orchestration](supervisor-orchestration.md)** - Run supervised delegation to approved specialist agents
- **[Engineering Team](engineering-team.md)** - Run a full SDLC task board with the supervisor and specialist squads
- **[Agentic Engine](agentic-engine.md)** - Drive the deterministic implement-verify-repair loop with bounded retries
- **[Factory Delegation](factory-delegation.md)** - Hand one bounded task to the factory, and the `.github/factory.json` contract it reads
- **[Module Manifest Versioning](module-manifest-versioning.md)** - Version `.github/starter-modules.json` and choose starter versus adopting-repository mode
- **[Autonomous Execution](autonomous-execution.md)** - Run the loop from a process, with engine-mediated tool permissions (optional overlay)
- **[Repo Self-Improvement](self-improvement.md)** - Run one bounded, evidence-based improvement iteration on the starter
- **[Tool Surface Matrix](tool-surface-matrix.md)** - Compare agent platforms and tool capabilities

## Runtime Integration

- **[Hermes Runtime](hermes-runtime.md)** - Integrate with Hermes stateful runtime
- **[Honcho Memory](honcho-memory.md)** - Use Honcho for durable agent memory

## Quick Reference

| I want to... | Read this |
|--------------|-----------|
| Get started quickly | [Starter Adoption](starter-adoption.md) |
| Understand the structure | [Starter Composition](starter-composition.md) |
| Use agents effectively | [Agentic Development Workflow](agentic-dev.md) |
| Build a throwaway prototype | [Static Prototypes](static-prototypes.md) |
| Build a browser game | [Game Development](game-dev.md) |
| Create custom skills | [Skills](skills.md) |
| Set up guardrails | [Hooks](hooks.md) |
| Enable MCP servers | [MCP Servers](mcp-servers.md) |
| Manage agent memory | [Memory Strategy](memory-strategy.md) |
| Add approval workflows | [Approval-Gated Handoffs](approval-gated-handoffs.md) |
| Run supervised delegation | [Supervisor Orchestration](supervisor-orchestration.md) |
| Run a full SDLC team | [Engineering Team](engineering-team.md) |
| Let a process run the loop | [Autonomous Execution](autonomous-execution.md) |
| Run a bounded repair loop | [Agentic Engine](agentic-engine.md) |
| Delegate one task to the factory | [Factory Delegation](factory-delegation.md) |
| Improve the starter autonomously | [Repo Self-Improvement](self-improvement.md) |
| Compare agent platforms | [Tool Surface Matrix](tool-surface-matrix.md) |
| Integrate Hermes | [Hermes Runtime](hermes-runtime.md) |
| Use Honcho memory | [Honcho Memory](honcho-memory.md) |
| Migrate existing setup | [Adopting Existing .github](adopting-existing-github.md) |

## Related Documentation

- [README](../../README.md) - Overview and quick start
- [QUICKSTART](../../QUICKSTART.md) - Fast app setup guide
- [TROUBLESHOOTING](../../TROUBLESHOOTING.md) - Common issues and solutions
- [Prompts](../../.github/prompts/) - Reusable task prompts
- [Agents](../../.github/agents/) - Specialist agent definitions
- [Skills](../../.agents/skills/) - Workflow playbooks
