# Phase 1: Project Discovery and Proposal

**Project:** AeroPilot  
**Phase:** 1 of 7, Discovery  
**Status:** Approved  
**Repository:** [Siddiqui125/AeroPilot](https://github.com/Siddiqui125/AeroPilot)

## 1. Executive summary

AeroPilot is an engineering-focused autonomous rocket-landing simulator. It will use a physics-based landing environment and reinforcement learning to train an agent to control a lander and attempt a safe landing.

The project is intended to demonstrate the complete engineering process, not just produce a trained model. We will define the problem and requirements, design the simulation and software architecture, implement the system, test it with repeatable experiments, and present the results through a visual dashboard and technical documentation.

For the first working version, AeroPilot will use Gymnasium's LunarLander environment as its baseline rather than building a new physics engine from scratch. This keeps the initial effort focused on control, learning, evaluation, and software design.

## 2. Problem statement

A lander approaching a surface must control its movement and orientation while managing limited thrust. It needs to reach a target area with sufficiently low speed and a stable attitude. Poor control can result in a hard landing, a missed target, or a crash.

AeroPilot will explore how an autonomous agent can learn this control task through repeated interaction with a simulated environment. The challenge is to make the agent's behavior measurable, reproducible, and understandable.

## 3. Product vision

Build an engineering simulation platform where a user can observe an autonomous lander, understand the conditions affecting its descent, and evaluate how well its controller performs through a visual dashboard.

A successful first release should make it possible to:
- Run a landing simulation.
- Train an autonomous agent.
- Watch the agent attempt a landing.
- View live telemetry and the outcome in a dashboard.
- Evaluate performance over multiple episodes.
- Review aggregate metrics and experiment results.
- Reproduce an experiment from saved configuration and random seeds.

## 4. Goals

### Primary goals

1. Establish a reliable baseline using Gymnasium LunarLander.
2. Understand and document the environment's observation space, action space, reward signal, and termination conditions.
3. Train an initial reinforcement-learning agent.
4. Evaluate the agent over multiple episodes, not just a single demonstration.
5. Build a dashboard that visualizes simulation behavior and key telemetry.
6. Build automated tests for core application behavior and experiment reproducibility.
7. Maintain clear technical documentation and a usable setup process.

### Secondary goals

- Compare more than one control strategy or learning algorithm if time and results justify it.
- Experiment with different environment settings and landing conditions.
- Make the software modular enough to support a custom environment in a later phase.

## 5. Out of scope for the first release

To keep the project achievable, the first release will not attempt to:
- Simulate a real-world launch vehicle with flight-certified physics.
- Provide guidance for controlling an actual rocket or spacecraft.
- Reproduce every physical effect involved in a real landing.
- Build a custom high-fidelity physics engine.
- Train a production-grade controller for real hardware.
- Support multiplayer, accounts, or cloud-hosted training unless later requirements justify them.

AeroPilot is a software simulation and learning project. Results in the simplified environment must not be interpreted as evidence of real-world flight capability.

## 6. Intended users

The initial audience is:

- **Project developer:** builds the environment integration, agent, evaluation pipeline, and dashboard.
- **Technical reviewer:** reviews the architecture, code quality, tests, and engineering decisions.
- **Portfolio viewer:** wants to understand the problem, see the simulator working, and inspect evidence of the agent's performance.

The dashboard should make the simulation understandable to someone with basic software or machine-learning knowledge without requiring them to read the implementation first.

## 7. Approved first-release experience

The first release will include a visual dashboard alongside the simulation and agent workflow.

A user should be able to:

1. Open the AeroPilot dashboard.
2. Select a simulation configuration or available trained model.
3. Start a landing attempt.
4. Watch the lander descend and respond to control actions.
5. View relevant telemetry, such as position, velocity, angle, and episode reward.
6. See whether the attempt landed successfully, crashed, or ended for another reason.
7. Review aggregate results from a batch of evaluation episodes.

The dashboard is part of the first-release direction. We will still build and validate the simulation and evaluation foundation before expanding the interface. Exact screens, controls, and metrics will be designed in Phase 4.

## 8. Approved technical direction

The following direction is approved at the discovery level. Specific versions, libraries, and architecture details will be validated in Phase 3.

| Area | Direction | Reason |
|---|---|---|
| Language | Python | Strong ecosystem for simulation and machine learning |
| Environment API | Gymnasium | Standard interface for reinforcement-learning environments |
| Baseline task | LunarLander | Provides a manageable landing-control problem |
| Learning library | Stable-Baselines3 | Practical starting point for established RL algorithms |
| Initial algorithm | PPO candidate | To be validated against a baseline |
| Interface | Visual dashboard with simulation view and live telemetry | Makes agent behavior and results observable |
| Testing | Pytest and repeatable evaluation runs | Verify software behavior and agent performance |
| Configuration | Versioned config files and recorded seeds | Support repeatable experiments |

The initial simulation will use Gymnasium LunarLander. Custom rocket dynamics are deferred until the baseline is working and its limitations are understood.

Reference implementation: [Farama Foundation Gymnasium](https://github.com/Farama-Foundation/Gymnasium)  
Environment reference: [LunarLander](https://gymnasium.farama.org/environments/box2d/lunar_lander/)

## 9. How success will be measured

We will define numerical targets after running a baseline and reviewing the environment's scoring behavior. The evaluation should include:

- **Landing success rate:** proportion of evaluation episodes ending in a successful landing.
- **Crash rate:** proportion of episodes ending in a crash.
- **Episode reward:** mean, spread, and distribution across episodes.
- **Landing stability:** final speed and angle, where the environment exposes suitable values.
- **Repeatability:** ability to rerun evaluation with documented settings and seeds.
- **Dashboard usability:** a reviewer can start or view a simulation and understand its reported state and results.
- **Setup usability:** a reviewer can install the project, run a simulation, and understand the results by following the documentation.

We will avoid declaring the agent successful based on one favorable episode.

## 10. Constraints and assumptions

### Constraints

- The first milestone should run on a typical developer computer.
- Training and evaluation should be possible without paid cloud services.
- Dependencies and setup steps must be documented.
- The initial environment is a simplified learning benchmark, not a high-fidelity aerospace simulator.
- Dashboard development must not block validation of the simulation and agent workflow.

### Assumptions to validate

- LunarLander provides enough complexity for the first demonstration.
- The selected learning library supports the chosen Gymnasium environment version.
- A useful dashboard can be built without introducing an unnecessarily large technology stack.
- Training time and hardware requirements will remain manageable for local development.

## 11. Key risks

| Risk | Potential impact | Mitigation |
|---|---|---|
| Dependency or Box2D installation issues | Delays local setup | Pin compatible versions and document setup |
| Agent does not learn reliable landings | Weak demonstration | Establish a baseline, inspect rewards, and compare approaches |
| Reward score is mistaken for real landing quality | Misleading evaluation | Report physical landing metrics alongside reward |
| Dashboard work grows too early | Delays core functionality | Validate simulation and evaluation first; build the dashboard in focused increments |
| Results vary between runs | Difficult to compare experiments | Record seeds, configurations, versions, and model checkpoints |
| Scope expands beyond the first release | Project becomes difficult to finish | Use explicit milestones and defer nonessential features |

## 12. Confirmed discovery decisions

The following decisions were confirmed by the project owner:

1. **Product direction: Engineering.** AeroPilot will be an engineering-focused simulator with an autonomous AI landing controller, not primarily an arcade-style game.
2. **First-release interface: Dashboard.** The first release will include a visual dashboard with a simulation view and live telemetry. The simulation and evaluation foundation will be validated before the dashboard is expanded.
3. **Environment strategy: Gymnasium.** Start with Gymnasium LunarLander. Consider custom rocket dynamics as a later extension after the baseline works.

These decisions establish the product direction for Phase 2. Implementation details and measurable acceptance criteria will be refined in the requirements and architecture phases.

## 13. Phase 1 exit criteria

- [x] The problem and product vision are agreed.
- [x] Goals and non-goals are understood.
- [x] Intended users and first-release experience are clear.
- [x] Initial technical direction and risks are documented.
- [x] Discovery decisions are confirmed.

<badge>Phase 1 complete</badge>

**Next phase:** Phase 2, Requirements Analysis. We will convert this approved proposal into functional requirements, non-functional requirements, use cases, priorities, and acceptance criteria.
