# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A specification-driven learning project to build a personal Todo Manager app using Claude Code step-by-step prompts. The specs are in the Word docs; the goal is to produce a **single `index.html`** with all HTML, CSS, and JS embedded.

- No build system, no dependencies, no server
- Delivery: `index.html` opened directly in a browser
- Storage: LocalStorage (Web Storage API)
- Language: Vanilla JS (ES6+), HTML5, CSS3

## Development

No build or install steps. To run, open `index.html` in a browser.

To verify data layer in browser DevTools console:
```js
localStorage.getItem('todos')
```

## Implementation Phases

Follow the prompts in `claude_code_prompts.docx` in order:

| Step | Focus |
|------|-------|
| STEP 01 | HTML structure + CSS layout (static skeleton) |
| STEP 02 | Data layer — 8 CRUD functions + LocalStorage |
| STEP 03 | UI rendering + DOM event binding |
| STEP 04 | Category filters + real-time stats |
| STEP 05 | Responsive design + edge case polish |

## Architecture

All code lives in a single `index.html`:
- `<style>` — all CSS
- `<body>` — 6 sections: header, stats, category tabs, input area, todo list, footer
- `<script>` — all JS (data layer + render layer)

### Data Model

```js
{
  id: string,        // Date.now() based UUID
  title: string,     // max 100 chars, required
  category: string,  // "업무" | "개인" | "공부"
  memo: string,      // max 200 chars, optional
  completed: boolean,
  createdAt: string  // ISO 8601
}
```

### Core JS Functions

- `loadTodos()` / `saveTodos(todos)` — LocalStorage I/O
- `addTodo(title, category, memo)` / `deleteTodo(id)` / `updateTodo(id, changes)` / `toggleTodo(id)`
- `getTodos(filter)` — returns todos filtered by category
- `getStats()` — returns `{ total, done, remaining, percent }`
- `renderTodos(filter)` / `updateStats()` — DOM updates

### Category Colors

| Category | Color |
|----------|-------|
| 업무 (Work) | `#3B82F6` (blue) |
| 개인 (Personal) | `#10B981` (green) |
| 공부 (Study) | `#8B5CF6` (purple) |

## Acceptance Criteria

All 10 must pass before the project is complete:

- AC-01: New todos appear immediately in the list
- AC-02: Blank titles are rejected
- AC-03: Checkbox toggles completion with strikethrough/fade
- AC-04: Edit → save updates the item
- AC-05: Delete shows confirmation before removing
- AC-06: Category tab filters the list
- AC-07: Progress bar reflects completion percentage
- AC-08: Data persists after page refresh
- AC-09: Works in Chrome 90+, Firefox 88+, Safari 14+, Edge 90+
- AC-10: Layout intact at 320px viewport width
