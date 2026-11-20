# Contributing to Our Projects

Thank you for contributing! To maintain code quality, stability, and a reliable release cycle, we follow a standard **Gitflow branching model**. Please review these guidelines before starting your work.

---

## 💡 Branching Strategy

Our repository structure revolves around two primary long-lived branches and three types of temporary supporting branches.

```mermaid
gitGraph
    commit id: "Initial Commit"
    branch dev
    checkout dev
    commit id: "Sprint Start"
    branch feature/login
    checkout feature/login
    commit id: "Implement Login UI"
    commit id: "Add Auth Logic"
    checkout dev
    merge feature/login id: "Merge Login"
    branch release/v1.0.0
    checkout release/v1.0.0
    commit id: "Bugfix & Version Bump"
    checkout dev
    merge release/v1.0.0 id: "Sync release to dev"
    checkout main
    merge release/v1.0.0 id: "Release v1.0.0" tag: "v1.0.0"
    checkout main
    branch hotfix/login-crash
    checkout hotfix/login-crash
    commit id: "Fix NullPointer"
    checkout main
    merge hotfix/login-crash id: "Apply Hotfix" tag: "v1.0.1"
    checkout dev
    merge hotfix/login-crash id: "Sync Hotfix to dev"
```

### 1. Permanent Branches

*   **`main` (Production)**
    *   Represents the current production-ready state of the application.
    *   Every commit to `main` must be tagged with a version number (e.g., `v1.0.0`).
    *   ⚠️ **Warning:** Direct commits to `main` are strictly prohibited.
*   **`dev` (Staging / Integration)**
    *   Serves as the main integration branch for new features and bug fixes.
    *   Reflects the latest delivered development changes for the next release.
    *   Once code in `dev` is stable, it is bundled into a release branch before moving to `main`.
    *   ⚠️ **Warning:** Direct commits to `dev` are prohibited; all changes must come via Pull Requests (PRs).

---

## 🚀 Supporting & AI Engine Branches

Supporting branches are short-lived and must be deleted after they are successfully merged.

### Feature Branches (`feature/*`)
Used to develop new features, codebase optimizations, or standard application logic.
*   **Source Branch:** `dev`
*   **Merge Target:** `dev`
*   **Naming Convention:** `feature/short-description` (e.g., `feature/login-page`)
*   💡 **Context:** Feature branches exist only as long as the feature is in development, then get merged back into `dev` via a Pull Request.

### Bugfix Branches (`bugfix/*`)
Used for non-urgent bug fixes, refactoring, or minor maintenance tasks that are planned for the next release (not immediate production hotfixes).
*   **Source Branch:** `dev`
*   **Merge Target:** `dev`
*   **Naming Convention:** `bugfix/issue-description` (e.g., `bugfix/resolve-memory-leak`)
*   🐛 **Fixes:** Resolves ongoing bugs in development/staging. These are merged into `dev` and will go to production in the next scheduled release cycle.


### Experiment & Research Branches (`experiment/*` or `research/*`)
Used for prototyping new model architectures, trying out new hyperparameters, or testing exploratory training scripts.
*   **Source Branch:** `dev` (or another stable checkpoint)
*   **Merge Target:** *None directly (typically)*
*   **Naming Convention:** `experiment/model-name-concept` (e.g., `experiment/transformer-attention-tweak`)
*   ⚠️ **Warning:** Do not commit large dataset files, model weights (`.bin`, `.pt`, `.safetensors`), or API keys to the repository. Use tracked storage (e.g., GCS, S3, or Git LFS) and `.gitignore`.
*   💡 **Context:** These are scratchpads. If an experiment is successful, standard practice is to write clean, modular code into a new `feature/*` branch targeting `dev`, rather than merging the messy experiment branch directly.

### Data & Preprocessing Branches (`data/*`)
Used to update data pipelines, preprocessing steps, features in feature stores, or data validation logic.
*   **Source Branch:** `dev`
*   **Merge Target:** `dev`
*   **Naming Convention:** `data/pipeline-change` (e.g., `data/tokenization-cleanup`)
*   🧪 **Validation:** Must run pipeline verification tests (e.g. verifying input/output schemas or tokenization distributions) before merging.

### Release Branches (`release/*`)
Used to prepare for a new production release (testing, bug fixing, and metadata updates).
*   **Source Branch:** `dev`
*   **Merge Target:** Both `main` and `dev`
*   **Naming Convention:** `release/vX.Y.Z` (e.g., `release/v1.0.0`)
*   🚀 **Action:** See the [Synchronization & Merge Rules](#-synchronization--merge-rules) below to ensure branch alignment.

### Hotfix Branches (`hotfix/*`)
Used to quickly address critical issues found in the production environment (`main`).
*   **Source Branch:** `main`
*   **Merge Target:** Both `main` and `dev`
*   **Naming Convention:** `hotfix/short-description` (e.g., `hotfix/inference-oom-patch`)
*   🚀 **Action:** Once resolved, the hotfix is merged into both `main` and `dev`. See below.

---

## 🔄 Synchronization & Merge Rules

To prevent `main` and `dev` from diverging, we must ensure they share a clean, linear history for tagged releases.

### ⚠️ The Squash-Merge Trap
*   Do **NOT** squash-merge `release/*` or `hotfix/*` branches.
*   If you squash-merge a release branch into `main` and separately squash-merge it into `dev`, Git will create two different commits with different hashes. To Git, these branches will have diverged, causing severe merge conflicts on future releases.

### ✅ Step-by-Step Release Synchronization
When `release/v1.0.0` (or a hotfix) is ready to close:

1.  **Merge into `main` (No Squash):**
    *   Merge the release branch using a standard merge commit (or fast-forward).
    ```bash
    git checkout main
    git pull origin main
    git merge --no-ff release/v1.0.0
    git tag -a v1.0.0 -m "Release v1.0.0"
    git push origin main --tags
    ```
2.  **Merge into `dev` (No Squash):**
    *   Bring the release corrections (like version bumps, final bug fixes) back into your main development stream.
    ```bash
    git checkout dev
    git pull origin dev
    git merge --no-ff release/v1.0.0
    git push origin dev
    ```
3.  **Ensure Parity (Final Catch-Up):**
    *   If any additional commits or tags were directly added during the release process, merge `main` back into `dev` to act as the final sync.
    ```bash
    git checkout dev
    git merge main
    git push origin dev
    ```
    *   *Note: Since dev already contains the merged release branch, this merge will typically be a clean fast-forward or a trivial merge commit, ensuring that all release tags and histories match perfectly.*

---

## 🧪 Pull Request & Code Review Process

To ensure high standards, all code changes must pass through a Pull Request (PR) before integration.

1.  **Create Your Branch:** Create a feature, bugfix, experiment, data, release, or hotfix branch locally using the conventions above.
2.  **Run Tests Locally:** 🧪 Validate that all unit tests, model checks, and linting pass before opening a PR.
3.  **Open a Pull Request:**
    *   Target `dev` for feature, bugfix, and data branches.
    *   Target `main` & `dev` for release/hotfix branches.
    *   Provide a clear summary of the changes and reference any related task/ticket IDs.
4.  **Review & Approve:**
    *   At least one peer review/approval is required.
    *   All automated CI/CD checks (including model eval tests) must pass.
5.  **Merge:**
    *   ✅ Use **Squash and Merge** for `feature/*`, `bugfix/*`, and `data/*` branches to keep `dev` history clean.
    *   ✅ Use **Standard Merge (`--no-ff`)** for `release/*` and `hotfix/*` branches to maintain history across both `main` and `dev`.
    *   Delete the source branch immediately after merging.

---

## 📝 Conventional Commits

We follow the **Conventional Commits** specification for all commit messages. This helps maintain a clean, readable git history and allows us to automate versioning and changelog generation.

### Commit Message Format
```text
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

### Common Types
*   **`feat`**: A new feature for the application or engine (e.g., `feat(inference): support streaming responses`).
*   **`fix` / `bug`**: A bug resolution (e.g., `fix(training): prevent gradient explosion in layer 4`).
*   **`refactor`**: Code changes that do not add a feature or fix a bug but improve structure/performance (e.g., `refactor(loader): lazy load training data`).
*   **`chore`**: Maintenance tasks, dependencies, build configurations, or metadata (e.g., `chore(deps): upgrade torch to v2.3`).
*   **`docs`**: Documentation updates (e.g., `docs(readme): add installation guide for cuda 12`).
*   **`test`**: Adding or updating test cases (e.g., `test(eval): add regression tests for cosine similarity`).

### 💡 Formatting Guidelines
*   Use the imperative mood in the description (e.g., "add support" instead of "added support" or "adds support").
*   Keep the first line under 72 characters.
*   Separate the subject line from the body with a blank line.
