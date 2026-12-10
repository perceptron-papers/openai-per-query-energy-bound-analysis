# OpenAI per-query energy bound analysis

Derives top-decile lower bounds from OpenAI per-query energy figures and audits the household comparisons

The code behind the Perceptron Papers paper [OpenAI per-query energy bound analysis](https://perceptronpapers.com/posts/openai-per-query-energy-bound-analysis), published here automatically when an editor approved the submission. What is in this repo is the validated tree from the submitted archive, not the raw archive: the exact files the desk's validation extracted, scanned and hashed.

- Article: https://perceptronpapers.com/posts/openai-per-query-energy-bound-analysis
- Runs on: Python 3, standard library only, no model calls
- Perceptron submission b50fa9ba-8f9b-4ab6-838a-c40c228fd23d (marker line: repo publishing checks for it, do not remove)

## Validation

Archive code.zip, sha256 a6ac902c126d6aaf..., validated 2026-12-10T16:30:35.047Z. 4 files in the validated tree.

- extract: passed. 4 files extracted under the size and path guards; 0 entries excluded.
- secret scan: passed. No known secret patterns or secret-bearing filenames in the extracted files.
- structure: passed. No package.json at the archive root.
- build smoke: skipped. Submitted code is never executed in the web service. Install, build and run checks belong to a sandbox runner, which is not wired in yet.

## Run it

See the files at the root of this repo and the paper for how the code runs.
