---
name: slackify
description: Format a message for copy and paste into Slack. Use when the user says "slackify", "/slackify", "format this for Slack", "make this Slack-ready", or pastes markdown or plain text and wants it to render correctly in a Slack message.
---

Convert the user's message into text that renders correctly when pasted into the Slack
**composer** (the WYSIWYG message box). Output the converted text in a fenced code block so it is
easy to copy.

The composer is not the Slack API. Angle-bracket mrkdwn (`<url|text>`, `<@U123>`, `<#C123>`) is
for API and webhook payloads only. Pasted into the composer, it shows up literally. Never emit it.

## Composer rules

Slack does not render standard markdown. Use these mappings:

- Bold: `*text*` (single asterisk). Never `**text**` — it renders literally.
- Italic: `_text_`.
- Strikethrough: `~text~`.
- Inline code: `` `text` ``.
- Code block: ```` ``` ```` fences, no language tag.
- Quote: `> text` at line start.
- Links: write the bare URL (`https://example.com/path`); the composer auto-links it. Put a
  plain-text label before it (`Dashboard: https://example.com/path`). Never `<url|text>` and never
  `[text](url)` — both render literally when pasted.
- URL characters: the composer reads `*`, `_`, `~` and `` ` `` inside a URL as formatting, and
  its link detection stops at `(`, `)`, `<`, `>`, `"`, `|` and spaces. In the query string and
  fragment, percent-encode each of these before output: `*` → `%2A`, `_` → `%5F`, `~` → `%7E`,
  `` ` `` → `%60`, `(` → `%28`, `)` → `%29`, `<` → `%3C`, `>` → `%3E`, `"` → `%22`, `|` → `%7C`,
  space → `%20`. Splunk wildcards (`source%3D*foo*`) and SPL functions (`if(isnull(x))`) are the
  common cases. Do not change the scheme, host, or path, and do not double-encode existing `%XX`.
- Never put punctuation (`.`, `,`, `—`, `)`) directly after a URL. Put a space or a line break
  after it, so the composer does not take the punctuation into the link.
- Long URLs: put each on its own line, after the label. Do not put a long URL inside a bullet
  mid-sentence; it wraps and can split the bullet marker from its text.
- Headings do not exist. Use a `*bold line*` on its own line instead of `#` / `##`.
- Tables do not render. Convert to a ```` ``` ```` code block with aligned columns, or to a
  bullet list.
- Bullets: a leading hyphen or "•" followed by a space. Numbered: "1." followed by a space. Slack's composer auto-formats these.
- Horizontal rules: use a blank line or `———`; markdown `---` renders literally.
- Emoji: `:shortcode:` (for example `:warning:`).
- Mentions: `@displayname` (the user finishes the autocomplete after pasting). Never `<@U123ABC>`.
  Channels: `#channel-name`. If the source has `<@U…>` IDs, keep the ID in a note or ask for
  names; do not invent names.

## Style

- Keep it short. Slack messages are chat, not documents.
- One idea per line. Use blank lines between paragraphs.
- Lead with the point (a bold one-line summary), then details, then links.
- Preserve all facts, URLs, and commands from the source text. Do not invent content.
- If the source already contains API-style `<url|text>` or `<@U…>`, convert it to the composer
  form above.
- If the source text is long, condense it; ask only if the intent is unclear.

## Output

A terminal wraps long lines at its width. When the user copies wrapped text from the terminal,
each wrap becomes a real newline, and Slack ends the link at that newline. So do not rely on
copy from the terminal when the message has a line longer than about 80 characters:

1. Write the converted message to a file, with no trailing whitespace on any line.
2. Copy the file to the clipboard: `pbcopy < FILE` on macOS, `wl-copy < FILE` or
   `xclip -selection clipboard < FILE` on Linux. Check the exit code.
3. If the copy succeeds, tell the user that the message is on the clipboard.
   If it fails (for example in a sandbox), give the user the exact copy command to run.

Also show the converted message inside a fenced code block, so the user can read it. Add one
sentence of commentary at most, only if a choice needs explanation.
