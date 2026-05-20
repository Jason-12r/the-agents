# Development Milestones: Domestic Selection + Math Modeling + Independent Entry

## Phase 1: Architecture Skeleton

Goals:
- Separate AstrBot, Hermes, OpenClaw, Workers, Memory into layers
- Enable independent operation for each layer
- Enable linked mode with unified protocol communication

Deliverables:
- Unified task protocol
- Unified path management
- Unified status events
- Unified health check

Verification:
- Any service can start independently without depending on others
- Linked startup can complete a complete task chain

## Phase 2: Independent Entry

Goals:
- AstrBot daily independent usable
- OpenClaw desktop daily independent usable
- Hermes Agent daily independent usable

Deliverables:
- Normalized startup scripts
- Desktop shortcuts point to stable entry
- D disk workspace convention

Verification:
- All three desktop entries can be used independently
- Downloads, cache, logs all go to D disk

## Phase 3: Main Workflow

Goals:
- Domestic selection workflow
- Math modeling competition workflow

Deliverables:
- Selection scorer
- Selection verification loop
- Math modeling chain
- Code experiment chain
- Paper and chart output chain

Verification:
- Input a domestic category term, get opportunity judgment and verification suggestions
- Input a competition problem, get modeling plan, code skeleton, and paper structure

## Phase 4: Quality and Review

Goals:
- Auto retry
- Auto downgrade
- Auto review
- Auto memory accumulation

Deliverables:
- Task history
- Error logs
- Screenshot archive
- Result versioning

Verification:
- Similar tasks can reuse historical experience
- Failed tasks can be reviewed and continued