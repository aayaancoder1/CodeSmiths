# Implemented design system

## Identity and visual structure

CodeSmiths uses a geometric document-and-link mark, a restrained green accent, editorial serif headings, and compact application typography. The entry and ten-step guided demo introduce the question-to-evidence path; workspace screens use task-specific layouts. Ask is a focused inquiry pane, Documents uses a library and details layout, and Graph pairs a relationship canvas with an accessible entity list.

## Tokens

`src/index.css` defines independent light and dark RGB-channel palettes for canvas, surface, surface hover, borders, primary/secondary/tertiary text, accent, and success/warning/danger/info states. `tailwind.config.js` maps those channels into semantic classes. Light is a warm near-white canvas with dark teal text; dark uses deep blue-green surfaces and a brighter accent. The themes were authored independently rather than automatically inverted.

## Behavior

Theme preference is Light, Dark, or System, persisted under `codesmiths.theme.preference`. Startup applies the stored theme before React renders. Focus has a visible ring; navigation closes with Escape and returns focus to its trigger. Interactive controls use concise transitions. `prefers-reduced-motion` reduces movement globally. Mobile navigation is an overlay, leaving the task width available. Text and controls reflow at 320–1920 px.

## Component rules

Prefer readable text and simple dividers over decorative card grids. Use status language only for actual backend responses; label sample material as synthetic at the point of use. Source document identifiers are references, not verified evidence passages. Favor inline recovery and direct links for unavailable states. Keep hierarchy from heading, description, content, and action. Graph offers list access alongside visual exploration.
