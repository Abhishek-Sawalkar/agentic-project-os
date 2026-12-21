# GLOSSARY

The one map of where things live. One file, grouped by feature, one line per entry. When it grows, shorten entries; do not split the file. The verifier flags drift. Delete any entry an agent could find in seconds by searching.

## Features
<!-- feature -> entry point | key files | tests | where errors surface -->
- **<feature>** -> `path/entry` | `path/a`, `path/b` | `tests/test_x` | `logs/..`, `ErrorName`

## Symptom index
<!-- symptom -> where to look first -->
- "<symptom or error text>" -> `<file or feature>`

## Terms
<!-- project words an agent would misread -->
- **<term>**: meaning.
