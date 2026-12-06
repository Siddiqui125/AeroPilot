# AeroPilot

**An AI-powered rocket landing simulator using reinforcement learning, physics-based simulation, and autonomous flight control.**

AeroPilot is an engineering and machine-learning project focused on training, testing, and visualizing an autonomous agent that can guide a rocket-like lander toward a safe, controlled landing.

The project will begin with the [Gymnasium](https://github.com/Farama-Foundation/Gymnasium) ecosystem and its LunarLander environment as a practical baseline. From there, we will build a structured application around simulation, autonomous control, telemetry, and measurable landing performance.

> **Project status:** Concept and discovery  
> **Implementation status:** Not started

## Vision

Build an end-to-end autonomous landing system that makes the process understandable and measurable: define requirements, model the problem, design the system, train an agent, evaluate its behavior, and communicate the results through a clear visualization.

## Initial objectives

- Understand and document the landing environment, its physics, observations, actions, and rewards.
- Establish a reproducible simulation baseline.
- Train an autonomous controller using reinforcement learning.
- Visualize the lander's state and the agent's decisions during a landing attempt.
- Measure performance using repeatable evaluation scenarios.
- Test reliability across different seeds and landing conditions.
- Document the architecture, experiments, limitations, and results.

## Initial scope

The first version is expected to explore these capabilities:

1. **Simulation engine** - run a repeatable lander environment and expose its state.
2. **Autonomous controller** - train and evaluate an agent that selects control actions.
3. **Visualization and telemetry** - show the landing attempt and useful metrics such as position, velocity, angle, reward, and outcome.
4. **Evaluation** - run multiple episodes and summarize landing success and failure patterns.

The exact feature set and user experience will be finalized during requirements and design. We will keep the first milestone focused on a working, measurable landing agent before expanding the simulator.

## Development approach

We will follow a staged software-development lifecycle. Each phase will produce a reviewed artifact before implementation moves forward.

| Phase | Focus | Main deliverable |
|---|---|---|
| 1. Discovery | Problem, vision, goals, and project boundaries | Project proposal |
| 2. Requirements | Users, use cases, functional and non-functional requirements | Requirements specification |
| 3. Logic and architecture | Environment, state/action model, reward strategy, components, and data flow | Technical design |
| 4. UI/UX design | Simulation view, controls, telemetry, and results experience | Interface design |
| 5. Implementation | Environment setup, baseline, agent training, and visualization | Working application |
| 6. Testing and validation | Unit, integration, reproducibility, and agent-performance tests | Test and evaluation report |
| 7. Documentation and release | Setup guide, architecture, experiment results, and demo | Portfolio-ready release |

## Initial technical direction

These are candidates, not final decisions:

- **Language:** Python
- **Environment/API:** Gymnasium
- **Starting environment:** LunarLander
- **Reinforcement learning:** Stable-Baselines3 with an algorithm such as PPO, subject to baseline experiments
- **Visualization:** Pygame or a lightweight dashboard, selected during design
- **Testing:** Pytest plus repeatable simulation evaluations
- **Version control:** Git and GitHub

We will verify library compatibility and choose the final stack during technical planning.

## Success criteria to define

The project should be evaluated with explicit metrics rather than a single successful demo. Candidate measures include:

- Landing success rate across a fixed evaluation set
- Mean and distribution of episode rewards
- Final horizontal and vertical speed
- Final landing position and angle
- Crash rate and other failure categories
- Training time and evaluation reproducibility

Target thresholds will be agreed during requirements and baseline experiments.

## Repository structure (planned)

```text
AeroPilot/
├── docs/
│   ├── proposal/
│   ├── requirements/
│   ├── architecture/
│   ├── design/
│   └── testing/
├── src/
│   └── aeropilot/
├── tests/
├── experiments/
├── configs/
├── README.md
└── pyproject.toml
```

The structure will evolve as the architecture becomes clearer.

## Reference

- [Farama Foundation Gymnasium](https://github.com/Farama-Foundation/Gymnasium)
- [Gymnasium LunarLander documentation](https://gymnasium.farama.org/environments/box2d/lunar_lander/)

## Working principles

- Make design decisions explicit and record why they were made.
- Keep experiments reproducible with documented configurations and random seeds.
- Separate simulation, agent logic, visualization, and evaluation where practical.
- Test behavior and report limitations honestly.
- Build incrementally, reviewing each phase before moving to the next.

---

**Next step:** Complete Phase 1, the project proposal and discovery, then define and approve the requirements before writing application code.
