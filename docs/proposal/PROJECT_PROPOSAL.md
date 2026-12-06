# Phase 1: Project Discovery and Proposal

**Project:** AeroPilot  
**Phase:** 1 of 7, Discovery  
**Status:** Draft for review  
**Repository:** [Siddiqui125/AeroPilot](https://github.com/Siddiqui125/AeroPilot)

## 1. Executive summary

AeroPilot is an experimental autonomous rocket-landing simulator. It will use a physics-based landing environment and reinforcement learning to train an agent to control a lander and attempt a safe landing.

The project is intended to demonstrate the complete engineering process, not just produce a trained model. We will define the problem and requirements, design the simulation and software architecture, implement the system, test it with repeatable experiments, and present the results through useful visualizations and documentation.

For the first working version, AeroPilot will use Gymnasium's LunarLander environment as its baseline rather than building a new physics engine from scratch. This keeps the initial effort focused on control, learning, evaluation, and software design.

## 2. Problem statement

A lander approaching a surface must control its movement and orientation while managing limited thrust. It needs to reach a target area with sufficiently low speed and a stable attitude. Poor control can result in a hard landing, a missed target, or a crash.

AeroPilot will explore how an autonomous agent can learn this control task through repeated interaction with a simulated environment. The challenge is to make the agent's behavior measurable, reproducible, and understandable.

## 3. Product vision

Build a clear, extensible simulation platform where a user can observe an autonomous lander, understand the conditions affecting its descent, and evaluate how well its controller performs.

A successful first release should make it possible to:
- Run a landing simulation.
- Train an autonomous agent.
- Watch the agent attempt a landing.
- Review telemetry and the outcome.
- Evaluate performance over multiple episodes.
- Reproduce an experiment from saved configuration and random seeds.

## 4. Goals

### Primary goals

1. Establish a reliable baseline using Gymnasium LunarLander.
2. Understand and document the environment's observation space, action space, reward signal, and termination conditions.
3. Train an initial reinforcement-learning agent.
4. Evaluate the agent over multiple episodes, not just a single demonstration.
5. Visualize simulation behavior and key telemetry.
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

- **Project developer:** builds the environment integration, agent, evaluation pipeline, and interface.
- **Technical reviewer:** reviews the architecture, code quality, tests, and engineering decisions.
- **Portfolio viewer:** wants to understand the problem, see the simulator working, and inspect evidence of the agent's performance.

The interface should make sense to someone who understands basic software or machine learning concepts without requiring them to read the implementation first.

## 7. Proposed user experience

A user should be able to:

1. Open AeroPilot and select a simulation or trained model.
2. Start a landing attempt.
3. Watch the lander descend and respond to control actions.
4. See relevant telemetry, such as position, velocity, angle, and episode reward.
5. See whether the attempt landed successfully, crashed, or ended for another reason.
6. Review aggregate results from a batch of evaluation episodes.

The exact screens, controls, and metrics will be designed in Phase 4.

## 8. Proposed technical direction

These are discovery-stage choices and remain subject to validation in Phase 3.

| Area | Initial direction | Reason |
|---|---|---|
| Language | Python | Strong ecosystem for simulation and machine learning |
| Environment API | Gymnasium | Standard interface for reinforcement-learning environments |
| Baseline task | LunarLander | Provides a manageable landing-control problem |
| Learning library | Stable-Baselines3 | Practical starting point for established RL algorithms |
| Initial algorithm | PPO candidate | To be validated against a baseline |
| Visualization | Environment renderer first; dashboard later if useful | Avoid building UI before the simulation works |
| Testing | Pytest and repeatable evaluation runs | Verify software behavior and agent performance |
| Configuration | Versioned config files and recorded seeds | Support repeatable experiments |

Reference implementation: [Farama Foundation Gymnasium](https://github.com/Farama-Foundation/Gymnasium)  
Environment reference: [LunarLander](https://gymnasium.farama.org/environments/box2d/lunar_lander/)

## 9. How success will be measured

We will define numerical targets after running a baseline and reviewing the environment's scoring behavior. The evaluation should include:

- **Landing success rate:** proportion of evaluation episodes ending in a successful landing.
- **Crash rate:** proportion of episodes ending in a crash.
- **Episode reward:** mean, spread, and distribution across evaluation episodes.
- **Landing stability:** final speed and angle, where the environment exposes suitable values.
- **Repeatability:** ability to rerun evaluation with documented settings and seeds.
- **Usability:** a reviewer can install the project, run a simulation, and understand the reported results by following the documentation.

We will avoid declaring the agent successful based on one favorable episode.

## 10. Constraints and assumptions

### Constraints

- The first milestone should run on a typical developer computer.
- Training and evaluation should be possible without paid cloud services.
- Dependencies and setup steps must be documented.
- The initial environment is a simplified learning benchmark, not a high-fidelity aerospace simulator.

### Assumptions to validate

- LunarLander provides enough complexity for the first demonstration.
- The selected learning library supports the chosen Gymnasium environment version.
- A useful visualization can be built without introducing a large frontend stack.
- Training time and hardware requirements will remain manageable for local development.

## 11. Key risks

| Risk | Potential impact | Mitigation |
|---|---|---|
| Dependency or Box2D installation issues | Delays local setup | Pin compatible versions and document setup |
| Agent does not learn reliable landings | Weak demonstration | Establish a baseline, inspect rewards, and compare approaches |
| Reward score is mistaken for real landing quality | Misleading evaluation | Report physical landing metrics alongside reward |
| Visualization work grows too early | Delays core functionality | Prove simulation and evaluation before expanding the UI |
| Results vary between runs | Difficult to compare experiments | Record seeds, configurations, versions, and model checkpoints |
| Scope expands beyond the first release | Project becomes difficult to finish | Use explicit milestones and defer nonessential features |

## 12. Discovery decisions to confirm

The following decisions will guide the requirements phase:

1. **Product direction:** Is the main deliverable an engineering simulator with an AI controller, rather than an arcade-style game?
2. **First-release interface:** Should the first release include a visual dashboard with live telemetry, or should we first deliver a command-line training and evaluation workflow with the environment renderer?
3. **Environment strategy:** Are we comfortable starting with Gymnasium LunarLander and considering custom rocket dynamics only after the baseline works?

Current recommendation: build an engineering-focused simulator, prove the AI and evaluation workflow first, then add a dashboard. Keep LunarLander as the initial baseline and treat custom dynamics as a later extension.

## 13. Phase 1 exit criteria

Phase 1 is complete when:
- The problem and product vision are agreed.
- Goals and non-goals are understood.
- The intended users and first-release experience are clear.
- Initial technical assumptions and risks are documented.
- Open decisions are resolved or explicitly deferred.

**Next phase:** Phase 2, Requirements Analysis. We will convert the approved proposal into functional requirements, non-functional requirements, use cases, priorities, and acceptance criteria.
