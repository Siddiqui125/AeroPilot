# Phase 2: Requirements Analysis

**Project:** AeroPilot  
**Phase:** 2 of 7, Requirements Analysis  
**Status:** Draft for review  
**Previous phase:** Phase 1, Discovery and Proposal (Approved)

## 1. Purpose

This document translates the approved project proposal into requirements that can be designed, implemented, and verified. It is a working draft. Requirements are not approved until reviewed by the project owner.

AeroPilot's goal is to simulate autonomous rocket and spacecraft-lander descent and safe landing across configurable planetary bodies. The initial supported bodies are Earth, the Moon, and Mars, with an extensible path to additional planets and moons. The first simulation dimension is 2D. Both reusable vertical-landing rockets and spacecraft landers are in scope, represented by configurable vehicle models. Python is the primary implementation language. Gymnasium is the reinforcement-learning environment interface and a reference for environment design; its LunarLander example may be used as a learning benchmark, but it is not the project's complete multi-planet physics model. AeroPilot will develop a configurable physics environment that models each selected body's relevant conditions and each vehicle's landing dynamics.

## 2. Stakeholders and user roles

| Role | Needs |
|---|---|
| Project owner / developer | Configure experiments, train and evaluate agents, inspect results, and maintain the codebase |
| Technical reviewer | Understand the architecture, verify engineering quality, and reproduce results |
| Portfolio viewer | Run or observe a demonstration and understand the agent's performance |

The first release does not require user accounts or multiple permission levels.

## 3. Business requirements (BR)

| ID | Requirement | Priority |
|---|---|---|
| BR-01 | The system shall provide a repeatable, physics-based simulated landing task for configurable planetary bodies, including Earth and other planets or moons. | Must |
| BR-02 | The system shall support training an autonomous reinforcement-learning landing agent. | Must |
| BR-03 | The system shall allow a user to run an episode using an available trained model. | Must |
| BR-04 | The system shall make the lander's behavior and key telemetry observable through a dashboard. | Must |
| BR-05 | The system shall evaluate agent performance over a configurable batch of episodes. | Must |
| BR-06 | The system shall preserve experiment settings and results so runs can be reviewed and reproduced. | Must |
| BR-07 | The project shall provide setup instructions and a clear technical explanation for reviewers. | Must |
| BR-08 | The architecture shall support adding planetary-body profiles and extending the landing physics without rewriting the agent, evaluation, or dashboard layers. | Must |

## 4. Functional requirements (FR)

### 4.1 Environment and simulation

| ID | Requirement | Priority |
|---|---|---|
| FR-ENV-01 | The application shall create and reset an AeroPilot Gymnasium-compatible landing environment using a selected planetary-body profile and vehicle configuration. | Must |
| FR-ENV-02 | The application shall support deterministic reset through an explicitly supplied random seed where supported. | Must |
| FR-ENV-06 | The environment shall load a planetary-body profile containing configurable physical parameters such as surface gravity and atmospheric properties where applicable. | Must |
| FR-ENV-07 | The environment shall model the vehicle's relevant landing properties, including mass, thrust capability, fuel or propellant limits, and aerodynamic effects where applicable. | Must |
| FR-ENV-08 | The environment shall calculate vehicle motion and landing state from the configured body, vehicle, and control inputs using documented physics assumptions. | Must |
| FR-ENV-09 | The system shall allow supported planetary-body and vehicle parameters to be changed through configuration rather than source-code edits. | Must |
| FR-ENV-10 | The system shall evaluate safe landing against explicit configurable criteria, including landing-zone bounds, vertical and horizontal speed, and vehicle attitude or stability. | Must |
| FR-ENV-11 | The environment design shall allow additional planetary profiles to be added without changing the agent interface. | Must |
| FR-ENV-12 | The first release shall implement a 2D landing simulation; a 3D simulation is outside the first-release scope. | Must |
| FR-ENV-13 | The first release shall support both reusable vertical-landing rocket vehicles and spacecraft lander vehicles through configurable vehicle models. | Must |
| FR-ENV-14 | The initial planetary profiles shall include Earth, the Moon, and Mars, with documented values and modeling assumptions for each. | Must |
| FR-ENV-03 | The simulation runner shall execute environment steps and capture observations, rewards, actions, termination, truncation, and available info. | Must |
| FR-ENV-04 | The runner shall distinguish successful landing, crash, and other episode endings using documented environment signals. | Must |
| FR-ENV-05 | The application shall support human-observable rendering for demonstration and dashboard use. | Must |

### 4.2 Agent and training

| ID | Requirement | Priority |
|---|---|---|
| FR-AG-01 | The application shall support training an initial reinforcement-learning agent using the selected compatible algorithm and library. | Must |
| FR-AG-02 | Training shall accept a configuration containing relevant hyperparameters, total training steps, and random seed. | Must |
| FR-AG-03 | The application shall save trained model checkpoints with associated metadata. | Must |
| FR-AG-04 | The application shall load a compatible saved model for inference. | Must |
| FR-AG-05 | The application shall record training progress and relevant reward information. | Should |
| FR-AG-06 | The design should permit comparison with a baseline or alternative algorithm in a later iteration. | Should |

PPO remains a candidate from Phase 1. The final algorithm and versions will be confirmed in Phase 3 after compatibility and baseline validation. The agent must interact through a stable Gymnasium-compatible interface so it can be trained and evaluated against different supported planetary scenarios.

### 4.3 Evaluation and experiment records

| ID | Requirement | Priority |
|---|---|---|
| FR-EVAL-01 | The user shall be able to configure the number of evaluation episodes. | Must |
| FR-EVAL-02 | Evaluation shall record per-episode reward, episode length, outcome, and available final-state metrics. | Must |
| FR-EVAL-03 | The application shall calculate aggregate success rate, crash rate, and reward statistics. | Must |
| FR-EVAL-04 | The application shall record the model identifier, environment settings, seed information, and software/configuration version for each experiment. | Must |
| FR-EVAL-05 | The user shall be able to inspect prior experiment summaries. | Should |
| FR-EVAL-06 | Evaluation shall not silently mix results from different models or configurations. | Must |

### 4.4 Dashboard

| ID | Requirement | Priority |
|---|---|---|
| FR-UI-01 | The dashboard shall provide a clear entry point to run a simulation with an available model. | Must |
| FR-UI-02 | The dashboard shall display the simulation view when rendering is enabled. | Must |
| FR-UI-03 | The dashboard shall display key live telemetry, including position, velocity, and angle when available from the environment. | Must |
| FR-UI-04 | The dashboard shall display the current episode state and final outcome. | Must |
| FR-UI-05 | The dashboard shall display evaluation summaries, including success rate, crash rate, and reward statistics. | Must |
| FR-UI-06 | The dashboard shall communicate loading, running, completed, and error states clearly. | Must |
| FR-UI-07 | The dashboard should allow users to select among available model checkpoints and supported configurations. | Should |
| FR-UI-08 | The dashboard shall allow the user to select a supported planetary-body profile and vehicle configuration before a simulation. | Must |
| FR-UI-09 | The dashboard shall display the selected world's relevant environmental parameters and the safe-landing criteria for the run. | Must |
| FR-UI-10 | The dashboard shall allow selection between the supported vertical-landing rocket and spacecraft-lander vehicle models. | Must |

Exact layout, chart selection, and dashboard framework are deferred to Phase 4.

### 4.5 Project documentation and developer workflow

| ID | Requirement | Priority |
|---|---|---|
| FR-DOC-01 | The repository shall document installation, environment setup, and commands to run the application. | Must |
| FR-DOC-02 | The repository shall document how to train, evaluate, and load a model. | Must |
| FR-DOC-03 | The repository shall document the environment observation space, action space, reward interpretation, termination behavior, physics assumptions, planetary parameters, and safe-landing criteria. | Must |
| FR-DOC-04 | Important technical decisions shall be recorded with context and rationale. | Must |
| FR-DOC-05 | The repository shall maintain a current project status, completed work, open decisions, and next steps. | Must |

## 5. AI development agent and project memory requirements

AeroPilot will use reusable agent skills to guide AI-assisted work across the software lifecycle. These skills support development; they are separate from the reinforcement-learning agent that controls the simulated lander.

| ID | Requirement | Priority |
|---|---|---|
| FR-AI-01 | The repository shall provide a concise, authoritative project context that an AI coding assistant can read before making changes. | Must |
| FR-AI-02 | The project shall define reusable skills for lifecycle activities such as requirements analysis, architecture/design, implementation, code review, and testing. | Should |
| FR-AI-03 | Each skill shall state its purpose, when to use it, required inputs, expected outputs, and completion checks. | Must |
| FR-AI-04 | AI-assisted changes shall respect approved requirements and documented architecture decisions. | Must |
| FR-AI-05 | At the end of a substantial work session, the project status shall be updated with completed work, changed files, decisions, unresolved questions, and next steps. | Must |
| FR-AI-06 | The AI assistant shall not treat an unapproved proposal or assumption as an approved project decision. | Must |
| FR-AI-07 | Project memory shall be stored in version-controlled repository documents, not depend solely on chat history or a model's private memory. | Must |
| FR-AI-08 | The project shall retain a traceable link between requirements, implementation tasks, and tests where practical. | Should |

### Proposed project memory layout

The following is a proposed structure, subject to Phase 3 repository and workflow design:

- `AGENTS.md`: instructions for AI coding agents and pointers to authoritative project documents.
- `docs/project/PROJECT_STATUS.md`: current phase, progress, blockers, and next actions.
- `docs/project/DECISIONS.md`: decision log with date, status, rationale, and consequences.
- `docs/project/ROADMAP.md`: phases and milestone tracking.
- `.agents/skills/<skill-name>/SKILL.md`: reusable skill instructions, if compatible with the chosen agent tooling.

The repository documents are the source of truth. Chat history is useful working context but is not the only record.

## 6. Non-functional requirements (NFR)

| ID | Quality area | Requirement | Priority |
|---|---|---|---|
| NFR-01 | Compatibility | The project shall support a documented, reproducible Python environment on a typical developer computer. | Must |
| NFR-02 | Maintainability | Environment integration, agent logic, evaluation, dashboard, and configuration should have clear module boundaries. | Must |
| NFR-03 | Reproducibility | Runs shall record seeds, configuration, model identity, and relevant dependency versions. | Must |
| NFR-04 | Reliability | Invalid configuration and missing/incompatible model files shall produce clear errors rather than silent failure. | Must |
| NFR-05 | Testability | Core logic shall be testable without requiring manual dashboard interaction. | Must |
| NFR-06 | Performance | The system shall support practical local training and evaluation; numerical performance targets will be set after a baseline is measured. | Should |
| NFR-07 | Usability | A first-time reviewer shall be able to follow the documented setup and launch a demonstration without editing source code. | Must |
| NFR-08 | Observability | Important simulation and training failures shall provide actionable logs or error messages. | Must |
| NFR-09 | Portability | The project shall avoid requiring paid cloud infrastructure for its core workflow. | Must |
| NFR-10 | Safety and scope | The application shall clearly state that the simulation is educational/research software and is not suitable for real-world vehicle control. | Must |
| NFR-11 | Physics transparency | Planetary and vehicle models shall document units, assumptions, simplifications, and known limitations; the system shall not imply high-fidelity accuracy where it has not been validated. | Must |
| NFR-12 | Extensibility | Planetary profiles and vehicle configurations should be data-driven and separated from core simulation and agent logic. | Must |

## 7. Primary use cases

### UC-01: Run a landing simulation

**Primary actor:** Project owner, technical reviewer, or portfolio viewer  
**Preconditions:** Application is installed; a compatible trained model and supported planetary-body/vehicle configuration are available.  
**Main flow:**
1. User opens the dashboard.
2. User selects a planetary body, vehicle configuration, available model, and supported simulation settings.
3. User starts a landing attempt.
4. The application loads the model and initializes the environment.
5. The agent selects actions and the environment advances.
6. The dashboard displays the simulation and available telemetry.
7. The application reports the final episode outcome and summary metrics.

**Alternate flows:** If the model cannot be loaded or the environment fails to initialize, the application displays a clear error and does not report a false result.

**Outcome:** The user can inspect the episode and its result.

### UC-02: Train an agent

**Primary actor:** Project owner / developer  
**Preconditions:** Dependencies are installed and a valid training configuration exists.  
**Main flow:**
1. User selects or supplies a training configuration.
2. User starts training.
3. The application initializes the environment and agent.
4. Training proceeds for the configured number of steps.
5. Progress information is recorded.
6. A model checkpoint and metadata are saved.

**Outcome:** A versioned model is available for evaluation and inference.

### UC-03: Evaluate a trained agent

**Primary actor:** Project owner / developer or technical reviewer  
**Preconditions:** A compatible trained model is available.  
**Main flow:**
1. User selects a model and evaluation configuration.
2. User sets the number of episodes and seed policy.
3. The application runs the evaluation episodes.
4. Per-episode outcomes and metrics are recorded.
5. Aggregate metrics are calculated and displayed.
6. The experiment record is saved.

**Outcome:** The user can judge performance across multiple episodes, rather than relying on a single successful run.

### UC-04: Resume AI-assisted project work

**Primary actor:** Project owner and AI development assistant  
**Preconditions:** The repository contains the project context and current status documents.  
**Main flow:**
1. The AI assistant reads `AGENTS.md` and the linked project context.
2. It checks the current phase, approved decisions, requirements, and open tasks.
3. It confirms the intended task against the current project state.
4. It performs only work within the approved scope.
5. It updates relevant documentation and project status after substantial changes.

**Outcome:** Work can continue across conversations and tools using repository-backed project memory.

## 8. Acceptance criteria for the first release

The first release will be considered functionally complete when:

- [ ] A documented local setup creates a working environment.
- [ ] The 2D AeroPilot Gymnasium-compatible physics environment can be initialized and stepped for Earth, the Moon, and Mars using documented planetary profiles.
- [ ] Both vertical-landing rocket and spacecraft-lander vehicle models can be selected and simulated.
- [ ] Planetary-body parameters and vehicle parameters can be selected through configuration.
- [ ] Safe-landing criteria are explicit, measurable, and tested.
- [ ] The environment architecture supports adding further planetary profiles without changing the agent interface.
- [ ] An agent can be trained using a documented configuration.
- [ ] A saved model can be loaded and used to run an episode.
- [ ] The dashboard displays a simulation and relevant live telemetry.
- [ ] Episode outcomes are classified and reported.
- [ ] Batch evaluation produces per-episode and aggregate results.
- [ ] Experiment metadata is saved sufficiently to reproduce or explain a run.
- [ ] Automated tests cover critical environment integration, evaluation calculations, configuration handling, and error paths.
- [ ] Project documentation explains setup, training, evaluation, limitations, and results.
- [ ] A reviewer can follow the documented workflow to run a demonstration.

Numerical agent-performance targets will be established after baseline experiments. A single successful episode is not sufficient evidence of reliable performance.

## 9. Traceability approach

Requirements will use stable identifiers (BR, FR, NFR, UC). During implementation, tasks and tests should reference these identifiers. This will allow us to answer:

- Which requirement does this feature satisfy?
- Where is it implemented?
- Which test verifies it?
- What is still incomplete?

## 10. Open decisions for review

These questions must be resolved before Phase 2 is approved or carried into the relevant later phase:

1. **Agent skill format:** Should we target the open Agent Skills convention using `SKILL.md` files, or a specific coding-agent platform's skill format? The proposed structure is platform-neutral in intent, but exact compatibility needs confirmation.
2. **Dashboard access:** Should the dashboard be a local web application opened in a browser, or a desktop application? Phase 1 confirms a dashboard but does not decide its delivery format.
3. **Training control:** Should the first release support starting training from the dashboard, or should training initially run through a command-line workflow while the dashboard focuses on simulation and evaluation?
4. **Experiment storage:** Is local file-based storage sufficient for the first release, or is a small local database preferred? The initial recommendation is file-based records to keep the baseline simple.
5. **Performance target:** After a baseline run, what minimum success rate should qualify the initial agent as a useful demonstration? We should set this from measured results, not invent a target before experimentation.

## 11. Confirmed project-owner decisions

The following scope decisions were confirmed by the project owner and are reflected in this requirements draft:

1. **Initial planetary bodies:** Earth, the Moon, and Mars.
2. **Simulation dimension:** 2D for the first release. A future 3D extension may be considered separately.
3. **Vehicle types:** Both reusable vertical-landing rockets and spacecraft landers are in scope.

These are confirmed requirements, not open questions. Detailed equations, parameter values, vehicle configurations, and model fidelity will be specified and validated during Phase 3 architecture and design.

## 12. Phase 2 exit criteria

- [ ] Business requirements reviewed and approved.
- [ ] Functional requirements reviewed and approved.
- [ ] Non-functional requirements reviewed and approved.
- [ ] Primary use cases reviewed and approved.
- [ ] First-release acceptance criteria reviewed and approved.
- [ ] AI agent skills and project-memory expectations agreed.
- [ ] Open decisions are resolved or explicitly deferred to a later phase.

**Next phase:** Phase 3, Technical Architecture and Design. This begins only after Phase 2 requirements are approved.
