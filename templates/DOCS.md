# Docs — Navigation Hub

> Source of truth for where things are and for current state. Not auto-loaded; the auto-loaded entry file is [AGENTS.md](../AGENTS.md), detail lives in the topic docs.

## Before you start

| Situation | Read first | Why |
|:---|:---|:---|
| Building, running, debugging | [gotchas.md](./gotchas.md) (if it exists) | <what it prevents> |
| <area of work, e.g. Changing the file format> | <doc, e.g. specs/format.md> | <what it prevents, e.g. older files must still load> |

## Current state

- <one line per item in progress, next or deferred, with a link. How a finished feature works goes in its spec, not here.>

## Architecture at a glance

<Short diagram or 3–6 lines: layers and how data or control moves through them.>

## Find by task

<Tasks an agent will actually do, each to the doc section and the entry-point code.>

| You need to… | Read | Code |
|:---|:---|:---|
| <task an agent will actually do, e.g. Add a CLI flag> | <doc § section, e.g. conventions.md § Flags> | `<path, e.g. src/cli/>` |

## Key code

<The main modules, types and components, with their role. Not a file list.>

| Module / type / component | Location | Purpose |
|:---|:---|:---|

## The docs

| Doc | What it is | Authoritative for |
|:---|:---|:---|
| [AGENTS.md](../AGENTS.md) | Auto-loaded entry file | Entry point |
| [DOCS.md](./DOCS.md) | This hub | Discoverability |
| <feature>.md | Spec: intent, how it works now, how it's built, decisions and context worth keeping | <feature> |
| <doc> | <role> | <subject> |

Context material (research notes, scaffolding) is listed here with a few words on what each file is.

<Docs that describe the past, if any: `docs/tasks/*`. Run `check_docs.py` with `--exclude 'docs/tasks/*'`.>

## Read order

1. AGENTS.md (already loaded)
2. This file
3. <next>

## File map

<Directory layout. Don't repeat files listed above.>

| What | Where |
|:---|:---|
