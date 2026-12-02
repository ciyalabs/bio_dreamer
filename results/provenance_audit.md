# What the dirty-tree flag means, and which verdicts it threatens

`bdtrack status` flags **416 of 1807** runs as recorded from a dirty tree. Four cited steps have **no clean run at all**, which read literally would mean three of the four hypotheses have no pinned provenance.

That reading is wrong, and the reason matters. Almost every run here was **recorded** by a script reading a result file the compute had already written — the notes say so. For those, `git_dirty` describes the tree when the RECORDER ran, not when the experiment ran. It is bookkeeping, not science.

The provenance question is therefore whether the artefact the recorder read is committed, and whether the script that produced it was committed too.

| step | clean | dirty | artefact committed | producer committed | provenance |
|---|---:|---:|---|---|---|
| 1.1 | 5 | 166 | yes | yes | **pinned** |
| 2.2 | 2 | 6 | yes | yes | **pinned** |
| 2.4 | 0 | 48 | yes | yes | **pinned** |
| 2.5 | 3 | 0 | yes | yes | **pinned** |
| 3.2 | 22 | 13 | yes | yes | **pinned** |
| 4.2 | 0 | 3 | yes | yes | **pinned** |
| 6.2 | 0 | 16 | yes | yes | **pinned** |
| 6.3 | 0 | 16 | yes | yes | **pinned** |
| 7.2 | 6 | 2 | yes | yes | **pinned** |

`clean`/`dirty` count the ledger's run records. `artefact` is the result file the recorder read; `producer` is the script that wrote it.

> **No real provenance gap among the cited steps.** Every one is pinned by a committed artefact and a committed producer, so the dirty flag on their run records reflects the recorder's working tree and nothing about the result. The honest statement for the paper is not *412 runs are not reproducible* but *the ledger records when a recorder ran on a dirty tree, which for after-the-fact recording says nothing about the experiment*.

What the flag DOES still mean: a run whose compute happened inside the tracked block — rather than being recorded afterwards — and which carries the flag, genuinely ran from uncommitted code. Those are worth separating, and `notes` distinguishes them: recorders say so in the first sentence.

