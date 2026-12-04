# Aurora Viewer research

Research on Aurora Viewer, organized by project. Each report describes the problem, the tests, the findings and possible next steps.

## Research projects

| Project | Research question | Status |
| --- | --- | --- |
| [Inter-region teleport stalls](teleport-stalls/README.md) | Where does a stalled teleport stop, and could the viewer recover? | Three live-grid studies identified two stall patterns. The cause remains open. |
| [Super-Potato graphics](super-potato/README.md) | How much can a lower world resolution help on integrated graphics? | Six offline scenes plus Market Quay on Intel UHD 770. [Potato and Super-potato with and without frame generation](super-potato/README.md#market-quay). |
| [Skipping sky hidden by opaque geometry](sky-depth/README.md) | How much GPU time can the viewer save by skipping sky hidden behind opaque surfaces? | The live grid test saved 8.86 ms of sky GPU time on the UHD 770 and 0.127 ms on the RTX 4070 Ti. |
