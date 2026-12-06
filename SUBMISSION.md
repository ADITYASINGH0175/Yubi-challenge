[Problem 5 & Autonomous Portfolio Management System]

Candidate Name: Aditya Singh
Institution & Roll Identifier: VIT Bhopal University | 23BCE11141
GitHub Repository Link: https://github.com/ADITYASINGH0175/Yubi-challenge
Target Commit Hash: PENDING-COMMIT-SHA

## 1. Problem Definition

The system must manage 50 heterogeneous client accounts across 504 simulated trading days. It must generate market data, propose and execute suitable allocations, preserve account constraints, and prove that no prohibited trade or compliance breach occurs.

## 2. Solution Approach

1. Initialize 50 accounts with cash, baseline holdings, risk limits, concentration limits, and prohibited assets.
2. Generate a deterministic seeded market snapshot.
3. Ask each account's rebalance agent for drift-correcting trades.
4. Pass every proposal through suitability and pre-trade compliance validation.
5. Execute approved proposals through a single ledger path.
6. Recalculate portfolio invariants after each day.
7. Report aggregate trades, breaches, ending value, and runtime.

The central trade-off is simplicity versus broad strategy optimization. Fixed target weights provide auditable behavior and make every rejected order explainable, while stochastic market data prevents a lookup-table solution. Real production trading would replace the rebalance policy while preserving the compliance boundary.

## 3. User Interface

The interface is a command-line runner that accepts account count, horizon, seed, and benchmark mode. Output reports approved/rejected trades, compliance breaches, value, and elapsed time.

## 4. System Architecture

The implementation uses Python dataclasses and a typed event loop. Market, policy, compliance, ledger, and orchestration components are separated. A seeded pseudo-random generator makes results reproducible. The portfolio and account invariants are recalculated in $O(A \cdot D \cdot P)$ time, where $A$ is accounts, $D$ is days, and $P$ is asset positions. Approved trades update cash and holdings only after validation.

## 5. Invariants, Concurrency, and Edge Conditions

Guarantees include non-negative holdings, sufficient cash, prohibited-asset rejection, concentration-limit enforcement, risk-limit enforcement, and exact ledger recording. Tests cover the full 50-account horizon, insufficient cash, prohibited assets, ledger execution, and the three-minute runtime ceiling.

## 6. Empirical Benchmarks

Local environment: Python 3.13.2 on Windows. Seed: 42. Horizon: 504 trading days. Accounts: 50. The sample run completed in approximately 0.12 seconds with 10,180 approved trades, 0 rejected trades, 0 compliance breaches, and a mean ending value of $149,745.88.

## 7. Trade-Off Analysis

The fixed target policy minimizes latency and state ambiguity but may miss dynamic alpha opportunities. A ledger snapshot is used instead of a database for deterministic sample execution. At 10x scale, 500 accounts and 5,040 days would still be modest, but concurrent agents, durable orders, and distributed market data would require partitioned account state, idempotency keys, and an append-only event store.

## 8. AI Assistance Audit Log

GitHub Copilot assisted with package structure, implementation, tests, and report drafting. One initial implementation assigned government bonds an 82.5% target, exceeding the 60% concentration limit and producing 25,200 breach observations. I diagnosed the target-weight formulation, reduced the government allocation to 55%, reserved the remaining allocation to cash/corporate limits, and reran the full invariant suite.
