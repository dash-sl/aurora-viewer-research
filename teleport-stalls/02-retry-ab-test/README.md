# Retry experiment · Does repeating setup earlier rescue a teleport?

## 1. The problem

In the pilot, the viewer sent movement at about two seconds and waited about five seconds to repeat an unanswered setup request. Could an earlier setup retry increase the number of confirmed arrivals?

## 2. The test

The experiment covered 50 live-grid handoffs. A trip entered the comparison when the source sent `TeleportFinish` and the viewer needed a fresh destination circuit. Within each successive pair of eligible handoffs, the viewer randomized which schedule ran first. The results include every assigned trip, even those that arrived before any retry was needed.

- **A** used the standard viewer schedule.
- **B** could resend the original `UseCircuitCode` sequence at about 0.9 and 1.8 seconds while setup remained unacknowledged. Both groups used the same movement trigger (a setup acknowledgement or the two-second fallback), ordinary reliable retries and final timeout.

The primary outcome was a matching movement confirmation from the main destination within 60 seconds of handoff, after the viewer sent its movement request. A session that ended before a known outcome or the deadline would be counted as incomplete.

## 3. The findings

| Schedule | Assigned | Arrived by 60 s | Unconfirmed at 60 s | Incomplete |
| --- | ---: | ---: | ---: | ---: |
| A. Standard | 25 | 23 | 2 | 0 |
| B. Two extra early retries | 25 | 23 | 2 | 0 |

Both stalls in group B exercised both extra retries and went on to time out. All 46 successful trips confirmed arrival in 364–435 ms. On all four stalls the seed capability succeeded, the features service returned HTTP 503, and the viewer recorded no recognized destination traffic through timeout. The observed difference in arrivals was zero. With two stalls per group, a smaller benefit or harm remains plausible.

The [assignment and measurements CSV](measurements.csv) includes trip number, group, 60-second outcome and number of early retries. Times are milliseconds from destination selection. `first_udp_ms` is the first recognized destination packet and `first_retry_ms` is the first setup resend. A blank means no event was recorded.

## 4. What came next

The next run used the standard retry schedule. One question remained open. Could packets reach the viewer and be discarded before the recorder saw them? The [handoff observation study](../03-live-grid-handoffs/README.md) counted packets at the receiving socket and also recorded when the viewer applied an arrival.
