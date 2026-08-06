# images/

Diagrams and figures for the guide.

**This folder is intentionally empty of images.** Every diagram in the guide is drawn in **ASCII art
inside the Markdown**, on purpose:

| Why ASCII instead of pictures | |
|---|---|
| ✏️ **Reproducible by hand** | You can redraw an ASCII diagram with a pen in 10 seconds during an exam. You can't redraw a rendered PNG. |
| 🔍 **Searchable** | `Ctrl+F` for `head` finds it inside the diagrams too. |
| 📦 **No dependencies** | Renders identically on GitHub, GitHub Pages, a terminal, `cat`, or a plain text editor. |
| 🩹 **Diffable** | A one-character fix to a diagram is a one-line diff, not a binary blob. |
| ♿ **Accessible** | Screen readers can read it. Text scales with the reader's font size. |

The whole point of the guide is to install a **drawing habit**, not to look polished.

---

## If you want to add your own images

Drop them here and reference them from any chapter with a relative path:

```markdown
![A three-node linked list](images/three-node-list.png)
```

Or, from inside `exercises/`:

```markdown
![A three-node linked list](../images/three-node-list.png)
```

### Suggestions if you're contributing

- **Format:** PNG for screenshots, SVG for diagrams (SVG scales and stays crisp on GitHub)
- **Naming:** lowercase with hyphens — `insert-at-beginning-step-2.svg`
- **Size:** keep files under ~200 KB so cloning stays fast
- **Alt text:** always write it — it's what a screen reader announces, and it shows if the image fails
  to load
- **Dark mode:** GitHub renders on both light and dark backgrounds. Avoid pure white or pure black
  backgrounds; transparent PNG/SVG with mid-tone strokes works in both
- **Don't replace the ASCII diagrams** — add alongside them. The ASCII versions are load-bearing.
