# Possible next steps for teleport stall research

The [research report](README.md) covers the three completed studies. The trip numbers below refer to the [handoff observation data](03-live-grid-handoffs/measurements.csv).

## Cases to use for comparison

- **Trip 14 and its follow-up, trip 15**, show a silent destination. Trip 14 has no first destination packet, records three movement resends and is marked superseded. Trip 15 holds the timeout for the same incident. Counting both as independent stalls would double-count it.
- **Trip 60** shows a responsive destination. Its setup and movement acknowledgements fall inside the successful ranges. It never records a region handshake or matching arrival. Trips 61–63 are attempts to leave that empty world.
- **The comparison route matters.** In the retry experiment, two directed routes produced both successful trips and timeouts. In the final, more detailed recording, ten stalled destinations later worked after a relog from a different source. Only the earlier experiment offers a same-route comparison, and its recorder could see incoming packets only after initial processing.

## Proposed tests

**Repeat the same routes on the live grid.** A success and a stall on the same directed route and build would make a useful pair. For a build comparison, the earlier and current builds could alternate in short blocks, one viewer at a time, with the avatar, network and settings held as consistent as possible. Recording the build for each request and retaining pre-handoff refusals, incomplete observations and follow-ups would keep the comparison interpretable. Follow-ups belong to the incident that prompted them.

**Compare the viewer’s record of each handoff.** Destination selection gives both trips a common starting point. From there, three comparisons on the viewer’s monotonic clock could narrow down the next test.

| Question | Viewer-side evidence | How it guides the next test |
| --- | --- | --- |
| Did the viewer send to the intended destination? | Compare the advertised peer with the peer used for setup and movement. Record the local send result and when the viewer opened, switched or closed the connection. | A wrong peer, a send error or an early local closure gives a specific viewer behavior to reproduce. If the socket accepted the send and received nothing from that peer, the trace cannot establish whether the destination received the request or sent a reply. |
| If packets arrived, where did local processing stop? | Compare counts at the socket with parse rejections, circuit lookup misses, movement acknowledgements, the region handshake and matching movement confirmation. | A recorded rejection has a local code path to examine. An acknowledgement followed by no recorded handshake or arrival identifies the trip 60 pattern. It leaves the remote cause open. |
| Did the screen agree with the recorded outcome? | Record whether and when the viewer accepted an arrival for this trip, applied it to the world, closed the progress screen or timed out. | A matching arrival that never appeared in the world points to the viewer’s handling of the confirmation. A screen that closed before confirmation points to the UI for a pending arrival. |

**Test the recovery UI with controlled event sequences.** Cases could include a normal arrival, a matching arrival after the screen would usually close, silence through timeout, and traffic without arrival. A further case is a late reply to the first request after a second request has started. A passing result would complete the correct trip once, keep arrival pending during unrelated traffic and offer a clear way to relog on timeout. On the grid, a stronger recovery measure would be whether movement actually works after the viewer reports arrival.

**Assess a possible return to the source separately.** A fresh movement confirmation matching the avatar and session would be a reason to examine that trip more closely. Did it come from the old region before closure? Did movement input then produce a position update from that region? Had the viewer already accepted a competing arrival at the destination? The recorded stalls showed source traffic followed by closure without a matching movement confirmation. They provide no evidence that an automatic return would have restored movement.

A follow-up report could give the number of confirmed arrivals, distinct stalls grouped by their first missing event, explicit refusals and incomplete observations, each with its denominator. Comparing those outcomes with time spent waiting and the state shown on screen would distinguish restored movement from a shorter wait or a change in the UI.
