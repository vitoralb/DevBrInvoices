# Cherry-Pick & Release Workflow Guide

This guide establishes the branch management and release workflow for the `notas` repository, detailing the dual-branch strategy between `dev` and `master`, known divergences, and the step-by-step procedure for safely cherry-picking features and bugfixes into production.

---

## 1. Branch Roles & Architecture

- **`dev` branch**:
  - **Purpose**: Active feature development, experimentation, and Sefin Nacional Homologação / RTC 1.6.0 testing.
  - **Stability**: Rapidly evolving, contains cutting-edge schemas, experimental tax structures (CBS/IBS), and preview APIs.
  - **Environment**: Serves as the base for active development containers (`make dev-spawn BIND=1`).

- **`master` branch**:
  - **Purpose**: Stable production code deployed to the live production stack (`notas-web-1`, `notas-db-1`, etc.).
  - **Stability**: Highly stable, battle-tested, strictly matching live production Prefeitura and Sefin Produção APIs.
  - **Deployment**: Only code committed to `master` may be deployed to production via `make prod-upgrade`.

---

## 2. Dual-Layout Architecture & Former Divergences

Historically, `dev` diverged from `master` to develop Sefin Nacional RTC / NT009 changes while production remained on layout `v1.01` (`NT004` / `20260209`).

**`master` now supports both Sefin Nacional layouts simultaneously** via environment configuration in `config/settings.py` and `core/nfse/nacional/provider.py`, eliminating the permanent branch divergence:

- **Layout packages & XSD references**:
  - `v1.01` (`core/nfse/nacional/schemas/v1_01/` + `core/nfse/nacional/xsd/nfse-esquemas_xsd-v1-01-20260209/`) — NT004 production baseline.
  - `v1.02` (`core/nfse/nacional/schemas/v1_02/` + `core/nfse/nacional/xsd/esquemas-xsd-producao-restrita-20261208/1.02/`) — NT009 Releases 1–3 (`finNFSe` and `indDest` under `infDPS`, `comExt/vFatura`, `trib/CST` & `cClassTrib` without `gIBSCBS`, Rule `E0859` omitting `cIndOp` for `CST=410`, Release 3 alphanumeric key patterns, and `<emitRepres>`).
- **Environment variables** (`config/settings.py`):
  - `NFSE_NACIONAL_LAYOUT_VERSION`: defaults to `"1.01"` when `ENVIRONMENT=prod` and `"1.02"` when `ENVIRONMENT=dev`.
  - `NFSE_NACIONAL_V102_XML_VERSION`: defaults to `"1.02"` (matching the official `20261208` `v1.02` XSDs and live `SefinNacional_1.8.0` Release 3; override to `"1.01"` only if targeting a `v1.02` endpoint still enforcing the older `20261124` `TVerNFSe` pattern).
  - `NFSE_NACIONAL_PROD_V102_URL` and `NFSE_NACIONAL_ADN_PROD_V102_URL`: production endpoint URLs used when `debug_mode=False` and `NFSE_NACIONAL_LAYOUT_VERSION="1.02"`. `NFSE_NACIONAL_PROD_V102_URL` defaults to `https://sefin.nfse.gov.br/v2` and `NFSE_NACIONAL_ADN_PROD_V102_URL` defaults to `NFSE_NACIONAL_ADN_PROD_URL` (`https://adn.nfse.gov.br/contribuintes`, as `adn.nfse.gov.br/v2` is ADN Recepção only).

When `NFSE_NACIONAL_LAYOUT_VERSION="1.01"` (the production default), `master` produces identical `v1.01` XML payloads and targets the existing production endpoints. Flipping production to `v1.02` is strictly an `.env` change once the new endpoints are verified.

---

## 3. Step-by-Step Cherry-Pick Procedure

When a feature, fix, or improvement developed on `dev` (or an `agent-*` branch off `dev`) needs to be released to production (`master`), follow this exact protocol:

### Step 1: Identify the Specific Commits on `dev`
Locate the commit hash(es) on `dev` containing the intended changes:
```bash
git log dev -n 10 --oneline
```

### Step 2: Switch to `master` and Ensure Clean Working Tree
```bash
git checkout master
git status
```
Verify that the working tree is clean.

### Step 3: Cherry-Pick the Target Commit(s)
```bash
git cherry-pick <commit-hash>
```

If merge conflicts occur in any of the known divergent files (`core/nfse/nacional/provider.py`, etc.):
- Resolve conflicts carefully by keeping the production-compatible stable code on `master`.
- Run `git status` and `git diff` to confirm only the intended changes are staged.
- Complete the cherry-pick:
  ```bash
  git cherry-pick --continue
  ```

### Step 4: Verify via a Reference Dev Stack on `master`
Before upgrading production, spawn a reference dev instance on `master` to run the test suite and verify stability in an isolated environment:
```bash
# 1. Spawn isolated dev container on port 8082 pointing to master
make dev-spawn PORT=8082 REF=master

# 2. Run the test suite against this dev instance
make dev-test PORT=8082

# 3. Destroy the verification container when done
make dev-destroy PORT=8082
```

### Step 5: Upgrade Production
Once verified on `master`:
```bash
make prod-upgrade
```
This rebuilds the production Docker image, restarts production containers, and executes pending migrations and `collectstatic`.

### Step 6: Return to `dev` for Continued Development
```bash
git checkout dev
```

---

## 4. Strict Golden Rules for AI Agents

1. **NEVER Execute `git push` Without Explicit User Instruction**:
   - Neither on `master` nor on `dev`.
   - Never push automatically; always wait for explicit instruction from the user.

2. **Never Run Tests on Production**:
   - Tests must strictly run inside development containers (`make dev-test`).

3. **Never Run Untested Layout Switches Directly in Production**:
   - Validate any `NFSE_NACIONAL_LAYOUT_VERSION` or `NFSE_NACIONAL_V102_XML_VERSION` change in Dev (`make dev-test`) and Homologação (`debug_mode=True`) before updating `.env` in production.
