# Contributing to GridSync-EV

Thank you for contributing to GridSync-EV. This guide details how to develop, test, and propose changes to the codebase.

---

## 1. Development Principles

* **Safety-First Code:** Any PR touching the coordination logic must preserve the physical safety boundaries specified in `AGENTS.md` (no charging setpoints below 6A or above 32A, and 95% transformer capacity caps).
* **Deterministic Tests:** Always verify that simulations reproduce identical results when seeded with fixed fixtures.
* **Type Safety:** Maintain strict TypeScript interfaces for frontend and Pydantic models for Python services.

---

## 2. Local Setup & Verification

```bash
# Backend & Optimization Tests
python3 -m unittest discover tests

# Frontend & Type Checking
npm install
npm run build
```

---

## 3. Pull Request Guidelines

1. Create a descriptive feature branch: `feature/your-feature-name` or `fix/issue-description`.
2. Ensure all unit tests pass before submitting.
3. Provide a clear summary of your changes in the PR description, referencing any relevant issues.
