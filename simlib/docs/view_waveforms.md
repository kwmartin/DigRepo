# NgSpice Waveform Viewer — Help

## Modes Overview

The viewer operates in one of four active modes. Only one mode is active at a time; the label panel shows a hint when a non-default mode is engaged.

| Mode | How to enter | How to exit |
|------|-------------|-------------|
| **Navigate** (default) | Always active unless another mode is on | — |
| **Marker** | Press **M**, then click in the plot | Click drops the marker and returns to Navigate |
| **Rect-zoom** | Press **Z**, then drag in the plot | Release mouse button completes the zoom |
| **Measure** | Waves → Toggle Measure mode, or **Shift+M** | Waves → Toggle Measure mode again, **Shift+M**, or **Esc** |

---

## Navigate Mode (Default)

Navigate mode is always active. It handles panning, zooming, cursor display, and all keyboard shortcuts.

**Example flow — inspect a signal:**
1. Open a `.raw` file (Ctrl+O or launch from the Sim UI).
2. Drag left/right in the plot area to pan through time.
3. Hold Ctrl and scroll the mouse wheel to zoom the time axis in or out (all subplots stay in sync).
4. Press Ctrl+0 to jump back to the start of the simulation.
5. Move the mouse over the plot — a dotted cursor line tracks across all subplots, and each plot shows the current time in its top-right corner.

### Panning

Drag anywhere in the plot area (not in the label panel) to pan in both X and Y simultaneously.

### Zooming

| Action | Effect |
|--------|--------|
| Ctrl+Scroll | Horizontal zoom, centred on the cursor (synced across all subplots) |
| Shift+Ctrl+Scroll | Horizontal **and** vertical zoom simultaneously |
| Ctrl+Alt+Scroll | Vertical zoom only (X unchanged) |
| Z + drag | Rubber-band rectangle zoom — drag to select an exact region |
| **Ctrl+F** | Restore initial zoom span (keeps current X position, restores Y range) |
| **Ctrl+B** | Undo last zoom or pan step (up to 50 steps) |
| **Ctrl+0** | Pan to the start of the simulation (t = 0) |
| **Ctrl+G** | Go to a specific time — type a value and unit, e.g. `1.5 ns` |
| **Ctrl+N** | **Normalize** — show exactly 2 clock periods centred on the current view position |

**Ctrl+N — Normalize** zooms in or out so that exactly 2 clock periods fill the window. The window is centred on the current view. If centering would extend past the beginning or end of the simulation, the window is shifted to stay within the data — it is never cropped shorter than 2 periods unless the simulation itself is shorter.

The clock period comes from the `PER` parameter (or `1/FCLK`) in the circuit's `.param` block. If neither is present, 1 ns is assumed and a warning appears on startup.

### Initial View

When the viewer first opens, it displays the first **20 clock periods** of the simulation, or the complete waveform if the simulation is shorter than 20 periods. This gives a useful starting view for typical clock-based circuits without requiring a manual zoom-out.

Pressing **Ctrl+F** or **Ctrl+0** always returns to this initial 20-period view.

### Buffer Loading

The viewer loads a rolling window of waveform data. When you pan or zoom near the edge of the loaded window, a background thread automatically loads the next section. Panning quickly to a very different time may show a blank area briefly while data loads.

**Points drawn.** A visible window with fewer than 2000 samples is drawn as it is. More samples are split
into 1000 equal-time groups, and each group draws its minimum and maximum sample, so at most 2000 points
are drawn per waveform. Peaks, glitches and edges stay visible. Zooming in or out by 2× or more re-reads
the data for the new window, so a zoomed-in view shows the real samples. The cursor value, markers and
measurements read the full data, not the drawn points.
After a zoom, pan or first display the waves are drawn 1 px wide at once, then redrawn at their normal
width piece by piece while the viewer is idle, visible subplots top to bottom; mouse and keys work
throughout.

### Label Panel

The label panel on the left of each subplot shows signal names in their waveform colour.

| Action | Effect |
|--------|--------|
| Click a name | Highlight that signal (bold name, thicker line) |
| Shift+click | Add/remove from highlight set without clearing others |
| Click highlighted name (alone) | Clear all highlights |
| Drag handle (right edge of panel) | Resize the label panel (capped at 25% of window width) |
| Scroll wheel in label panel | Scroll the label list vertically (when labels overflow) |

---

## Marker Mode

Markers are yellow dashed vertical lines placed at specific times. Each marker shows its time, the y-value of the closest waveform at the click position, and an interpolated dot on every waveform.

**Example flow — measure a propagation delay:**
1. Press **M** — "click to place marker" appears in the label panel.
2. Click at the rising edge of the input signal → **M0** is placed.
3. Press **M** again and click at the rising edge of the output → **M1** is placed.
4. The info bar at the bottom shows: `M0: 100.00 ps [0.4]   M1: 163.00 ps [0.4]   M0→M1: +63.00 ps`
5. While the mouse is over the plot, a blue bracket near the top shows `M0→C: +… ps` live.

### Marker Display

- **Time label** — shown at the top of the marker line (e.g. `163.00 ps`).
- **Y-value** — shown on a second line below the time, taken from the waveform closest to where you clicked. Only the subplot where you placed the marker shows a y-value; subplots that receive the marker via x-sync show just the time.
- **Dots** — an interpolated dot in each waveform's colour is drawn at the marker time.
- **Info bar** — at the bottom of each subplot: `M0: … [y]   M1: … [y]   M0→M1: Δt`.
- **M0→cursor bracket** — a blue bracket near the top of each plot while the mouse is in the plot area.

### Marker Actions

| Action | Effect |
|--------|--------|
| Press **M**, then click | Drop a marker at that time |
| **Ctrl+M** | Delete the most recently placed marker |
| Right-click in plot area | Context menu — delete last marker |

---

## Measure Mode

Measure mode lets you draw a line between two points on a waveform and read off ΔX, ΔY, and frequency.

**Example flow — measure a rise time:**
1. Open Waves → Toggle Measure mode, or press **Shift+M** (a red **MEASURE** label appears in the label panel, status bar confirms mode is ON).
2. Click and drag from the start of a rising edge to the end of it.
3. Both endpoints snap to the closest waveform value at the cursor's X position.
4. The status bar shows: **X1 · Y1 · X2 · Y2 · ΔX · ΔY · FREQ** (1/|ΔX|, auto-scaled to Hz/kHz/MHz/GHz).
5. Release the mouse — the measurement line stays visible until you draw a new one or exit.
6. Press **Shift+M** again (or **Esc**, or Waves → Toggle Measure mode) to exit; the line clears.

| Key / Action | Effect |
|---|---|
| **Shift+M** | Toggle Measure mode on/off |
| **Esc** | Exit Measure mode |
| **Drag in plot** | Draw a measurement line between two points |

---

## Expand / Collapse

Double-clicking the header label of a subplot expands it to fill the full viewer window, hiding all other subplots. Double-clicking again restores the original layout.

**Example flow:**
1. Run a simulation — the viewer shows Supply Current, TST_INVRTRS, and other subplots in a splitter.
2. Double-click the "Supply Current" header label → that subplot fills the window.
3. Zoom and pan freely — all navigation shortcuts work normally in expanded view.
4. Double-click the header label again → all subplots restore to their previous sizes.

| Action | Effect |
|--------|--------|
| Double-click subplot header label | Expand that subplot to fill the window |
| Double-click header label again | Restore all subplots |
| Shift+double-click header label | Hide that subplot |

Expanding requires at least two visible subplots. Hidden subplots are remembered and restored correctly when expanding/collapsing.

---

## Reordering Waveforms and Subplots

| Action | Effect |
|--------|--------|
| Drag a signal name up/down in the label panel | Reorder that signal within its subplot |
| Drag a subplot header label up/down | Reorder the subplots in the splitter |

While dragging a signal name, the source row highlights red and the destination row highlights green.

---

## Cross-Subplot Copy

Hold **Ctrl** and drag a signal name from the label panel into a different subplot to copy that waveform there. A small label pixmap tracks the drag. Dropping onto the source subplot is a no-op.

---

## Deleting Waveforms and Subplots

| Action | Effect |
|--------|--------|
| Right-click a signal name in label panel | Context menu — delete that individual signal |
| Right-click label panel → Delete this graph | Remove the entire subplot |
| Right-click plot area → Delete this graph | Remove the entire subplot |

---

## Print

| Action | Effect |
|--------|--------|
| Ctrl+P | Print all visible subplots to a printer (landscape) |
| File → Save As (PDF, PNG, JPG)… (Ctrl+S) | Save the waveforms; the kind follows the chosen type or the ending of the name |

Both render with a white background and dark waveform lines for printing. Hidden subplots are omitted.

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| **F1** | Open this help window |
| **F2** | Show or hide the line of key shortcuts at the top |
| **Ctrl+O** | Open a `.raw` waveform file |
| **Ctrl+W** | Close the viewer |
| **Ctrl+P** | Print |
| **Ctrl+S** | Save as PDF, PNG or JPG |
| | |
| **Drag** | Pan (x and y) |
| **Ctrl+Scroll** | Horizontal zoom (cursor-centred, all subplots synced) |
| **Shift+Ctrl+Scroll** | Horizontal + vertical zoom |
| **Ctrl+Alt+Scroll** | Vertical zoom only |
| **Z + drag** | Rubber-band rectangle zoom |
| **Ctrl+F** | Restore initial zoom span (first 20 periods or full waveform) |
| **Ctrl+B** | Zoom back one step |
| **Ctrl+0** | Pan to simulation start (t = 0) |
| **Ctrl+G** | Go to a specific time |
| **Ctrl+N** | Normalize — show 2 clock periods centred on the current view |
| | |
| **M + click** | Drop a marker |
| **Ctrl+M** | Delete the last marker |
| | |
| **Shift+M** | Toggle Measure mode on/off |
| | |
| **Alt+M** | Focus the Sim UI main window |
| **Esc** | Cancel current mode (M, Z, or Measure) |
| | |
| **Dbl-click header label** | Expand / collapse subplot |
| **Shift+Dbl-click header label** | Hide subplot |
