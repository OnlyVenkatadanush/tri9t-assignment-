# Technical Approach & Limitations

This document outlines the technical approach, design decisions, and limitations of the minimal viable solution built for the Tri9T AI Internship Assignment.

## Limitations and Design Trade-offs

### 1. Versioning: Path-Based Matching Limitation
*   **Limitation:** The versioning system uses a exact path-based matching (`heading_path`) and hierarchy position to match nodes between document versions. If a section is renamed or moved (e.g. `2.2 Cuff Specifications` becomes `2.3 Cuff Specifications` or moves under `3. Device Operation`), it is treated as a **completely new node**.
*   **Design Rationale:** This prevents complex graph matching, tree edit distance algorithms, or heavy NLP/semantic alignment models, keeping the solution simple, deterministic, and extremely fast to run.
*   **Alternative (Not Implemented):** A more robust solution might use Levenshtein distance on section headings or semantic embeddings, but this is avoided to comply with the minimal design constraints.

### 2. Change Detection: Strict Hash Comparison
*   **Limitation:** A node is marked as `CHANGED` if and only if its SHA-256 content hash (representing the combined text of heading and body text) changes. 
*   **Design Rationale:** We cannot distinguish minor wording changes, typos, formatting adjustments, or whitespace updates from major requirement changes. Any change in bytes is treated as a modification.
*   **Diff Generation:** Instead of a complex AST-based visual diff, we use standard line-based `difflib.ndiff` to produce a brief unified diff text summary of changes.

### 3. Search: Simple LIKE Queries
*   **Limitation:** Search utilizes SQLite `LIKE` operator querying on both the headings and the body text.
*   **Design Rationale:** It does not support fuzzy search, TF-IDF ranking, vector indexing, synonym expansion, or stop-word filtering. If search query term order varies, or if there are spelling variations, results may not match.

### 4. Staleness Detection: Purely Hash-Based
*   **Limitation:** Test case generations are pinned to a list of node IDs and their SHA-256 content hashes at the time of generation. Staleness detection checks if any of the source nodes' current hashes in the database differ from the hashes recorded during generation.
*   **Design Rationale:** It has no semantic reasoning or impact scoring (e.g. determining if a modified paragraph actually affects the generated QA steps). Any hash mismatch instantly marks the test cases as `STALE`.

---

## Technical Stack & Architecture

- **Web Framework:** FastAPI for routing and validation.
- **ORM:** SQLAlchemy with SQLite for transactional local storage.
- **PDF Parser:** Custom parser built on top of `pypdf` mapping numbering prefixes to levels via stack-based hierarchy tracking.
- **LLM Client:** `google-generativeai` with a realistic mock fallback mechanism in case API credentials are not provided.
