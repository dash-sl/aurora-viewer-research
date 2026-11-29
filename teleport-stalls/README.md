# Where do inter-region teleports stall?

## 1. The problem

Two inter-region teleports left the progress screen open until relog. The research began with three questions. Where does the handoff stop? Could a change in the viewer explain the stalls? Does the old region remain usable if arrival in the new one fails?

One later trip showed why a responsive connection can be misleading. The destination replied within **211 milliseconds**. The progress screen eventually closed onto an empty or frozen world. Three further teleport requests produced no new destination, and the session ended with a logout after more than five minutes.

## 2. The tests

The three live-grid studies used different entry criteria. The first two counted handoffs that reached a fresh destination connection. The third counted every teleport request, including a refusal before handoff and further requests made during a stall.

| Test | Research question | Result |
| --- | --- | --- |
| [Pilot](01-pilot/README.md) | On 17 handoffs to a fresh destination connection, did the simulator confirm arrival within 60 seconds? | 15 arrivals and 2 timeouts. In both stalls the viewer sent movement before it retried setup. |
| [Randomized retry test](02-retry-ab-test/README.md) | On 50 handoffs, did adding setup retries at about 0.9 and 1.8 seconds improve arrival by 60 seconds? | 23 of 25 arrived on each schedule. Both stalls assigned to early retries exercised both retries. |
| [Handoff observation](03-live-grid-handoffs/README.md) | With standard retries, what was the first missing event at the viewer? | Across 119 requests there were 102 arrivals, 12 distinct stalls, one refusal before handoff and four follow-up requests during existing stalls. Twelve logins were counted separately. |

In the final study, arrival required a movement confirmation from the intended destination that matched the avatar, session and region. Elapsed times below start when the viewer selected the destination. The earlier wait for the source region to respond falls outside that interval.

## 3. The findings

| What the viewer recorded | 102 confirmed arrivals | 11 stalls with a silent destination | 1 stall with a responsive destination |
| --- | --- | --- | --- |
| First UDP packet from destination | 182–344 ms | None | 211 ms |
| Destination acknowledged movement request | 363–598 ms | None | 411 ms |
| Region handshake received | 361–598 ms | None | None |
| Avatar arrival confirmed | 363–598 ms | None | None |
| Teleport screen closed | 1.5–2.8 s | 62.5–63.2 s | 62.8 s |

In **11 stalls**, zero packets from the expected destination reached the viewer’s socket. The viewer retried movement three times and the connection timed out around 100 seconds. Counting packets before parsing places the first missing event at the socket. The trace cannot show whether setup reached the destination or whether a reply was lost on its way back.

In **the remaining stall**, the destination acknowledged movement within the usual time range. The viewer never received the region handshake or confirmation that the avatar had arrived. A check based on incoming traffic alone would have classified this empty-world case as healthy. [Trip 60 in the per-trip measurements](03-live-grid-handoffs/measurements.csv)

The features service returned repeated HTTP 503 (“service unavailable”) responses in **12 of 12 stalls and 0 of 102 arrivals**. On every successful trip, movement confirmation preceded the viewer’s first request for those features. The source region also sent traffic during every stall, then signalled closure around 50 seconds, before the progress screen disappeared. None of those source connections delivered a matching movement confirmation.

## 4. What’s next

1. **Compare successful and stalled trips on the same route.** The viewer can record which peer it selected for setup and movement, whether it kept that connection open, and how it handled each incoming message. A difference at one of those steps would give a specific behavior to reproduce. A successful local send followed by silence leaves the remote cause open.
2. **Compare viewer builds.** Alternating an earlier build and the current build over the same routes, one viewer at a time, could show whether either stall pattern varies by build. Two useful comparisons are the number of stalls and the first missing event. The earlier retry experiment tested only one change in behavior.
3. **Test how the viewer handles unconfirmed arrival.** On trip 60 the progress screen closed while arrival was still pending. A prototype could explain the wait, accept a late confirmation and offer a relog on timeout. A return to the source would need evidence that the avatar can still move there. None of the 12 stalls demonstrated that.

The final study covered one viewer on the live grid. Ten stalled destinations later accepted a teleport from a different source after a new login. No successful trip in this study repeated the exact source–destination pair of a stall. The sample cannot establish a cause, date a regression or estimate a grid-wide failure rate.

The [continuation protocol](continuation.md) describes how to repeat the tests and what to measure next. The [per-trip data and reproduction instructions](03-live-grid-handoffs/README.md#reproducing-the-aggregate-tables) let you check the figures above.
