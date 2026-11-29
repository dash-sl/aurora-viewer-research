# Handoff observation · Where does arrival stop?

## 1. The problem

The retry experiment left two possibilities open. The viewer might receive no packets from the destination, or packets might reach its socket and then be discarded. A second question was whether the source region still recognized the avatar during a stall.

## 2. The test

The series covered 119 teleport requests on the live grid with the standard transport and retry schedule. The target was around 100 requests, so the tables report both the first 100 and the full series. Twelve logins carry a separate label. A reported stall marked the start of an incident. Recording continued until recovery, timeout or logout.

The recorder counted destination UDP at the receiving socket **before parsing**. It also tracked sends, acknowledgements, the region handshake, movement confirmation, HTTP capability responses, source traffic and progress-screen closure. A confirmed arrival required a movement request accepted by the local socket followed by a reply matching the destination, region, avatar and session. The recorder used UTC to correlate private events and a monotonic clock to measure elapsed time from destination selection. It reported no gaps in this series.

## 3. The findings

| How the request ended | First 100 | All 119 |
| --- | ---: | ---: |
| Confirmed arrival | 84 | 102 |
| Main circuit timed out | 10 | 11 |
| Explicit refusal before destination handoff | 1 | 1 |
| Superseded by a later request | 4 | 4 |
| Session ended by manual logout | 1 | 1 |

The first 100 requests included 11 distinct stalls. The full series contained 12 distinct stalls, 102 arrivals, one refusal and four follow-ups made during existing stalls. Trip 15 recorded the timeout for the stall that began on trip 14. Trips 61–63 followed trip 60. All 12 initiating stalls received a destination matching the request.

| Milestone after handoff | 102 confirmed arrivals | 11 stalls with a silent destination | 1 stall with a responsive destination |
| --- | --- | --- | --- |
| First incoming destination UDP | 182–344 ms | None | 211 ms |
| Acknowledgement of movement request | 363–598 ms | None | 411 ms |
| Region handshake | 361–598 ms | None | None |
| Confirmed arrival | 363–598 ms | None | None |
| Repeated `SimulatorFeatures` HTTP 503s | 0 of 102 | 11 of 11 | 1 of 1 |

**Destination.** In 11 stalls, no datagram from the intended destination reached the viewer’s socket. The viewer used all three movement resends. On trip 60 the destination acknowledged setup and movement on time and kept sending packets. Neither a region handshake nor an arrival confirmation reached the viewer. When the progress screen closed, the world appeared empty or frozen. Three follow-up requests received no new destination, and the session ended with a manual logout after more than five minutes.

**Services.** The seed capability, which supplies the region’s service endpoints, succeeded on every arrival and every initiating stall. The first features-service 503 on a stall came 973–1,623 ms after handoff. Every successful trip had already confirmed arrival before its first features request. A repeat run could test whether these errors continue to cluster on stalled trips. The observed timing gives little reason to delay arrival until the features service responds.

**Source region and screen.** In all 12 stalls, the source sent traffic and then signalled closure 49.6–50.2 seconds after handoff. The viewer closed the progress screen at 62.5–63.2 seconds. No matching movement confirmation arrived from any source, so the trace leaves open whether the avatar could still move in the old region.

## 4. What’s next

Repeating a directed route could capture a success and a stall with the same instrumentation. In this series, ten stalled destinations later worked from a different source after a new login. The changes in source, session and time prevent attributing the result to any one of them. The routes sampled by one viewer also give no estimate of the failure rate across the grid.

For a silent stall, a comparison could check which peer the viewer used for each send and whether it changed or closed the connection before timeout. For a responsive stall like trip 60, the more useful question is which incoming messages passed the viewer’s checks and what triggered screen closure while arrival was pending. The [continuation protocol](../continuation.md) sets out how to test these cases and what would count as recovery.

## Reproducing the aggregate tables

The [per-trip CSV](measurements.csv) contains all 131 observations in their original order. Filter `kind` to `teleport` for the 119 requests in this study. The other 12 rows are logins. The four requests with a value in `follow_up_to` occurred during an existing stall. That value points to the trip where the stall began. For example, trip 14 had no incoming destination packets. Its follow-up, trip 15, recorded the timeout for that same stall.

| Columns | How to read them |
| --- | --- |
| `trip`, `kind`, `outcome`, `follow_up_to` | Observation number, login or teleport, how the request ended, and the earlier trip if this was a follow-up. A superseded request was overtaken by a later one. |
| `handoff_ms`, `elapsed_to_outcome_ms` | Milliseconds from request start to destination selection or to the recorded outcome, respectively. A superseded request has no terminal event time. |
| `first_raw_ms`, `setup_send_ms`, `setup_ack_ms`, `movement_ms`, `movement_ack_ms`, `movement_resends` | First incoming destination packet, connection setup and movement sends, and their acknowledgements. Resends are a count. |
| `handshake_ms`, `arrival_ms`, `ui_applied_ms`, `screen_closed_ms` | Destination region handshake, matching arrival confirmation, viewer applying arrival and progress screen closing. |
| `seed_result_ms`, `features_ok_ms`, `first_503_ms`, `features_503_count` | Seed capability response, successful features response, first HTTP 503 from the features service, and number of those 503 responses. |
| `raw_destination`, `bad_destination`, `off_circuit`, `source_udp` | Counts of incoming destination packets, destination packets rejected during parsing, destination packets without a matching circuit, and source packets observed during the handoff. Counts can include traffic after arrival. |
| `source_close_ms`, `source_matching_movement`, `recording_gap` | Time when the source signalled circuit closure. The two flags record whether the source confirmed movement for this avatar and whether the recorder reported a gap (1 for yes, 0 for no). |

Except for the two request-start times above, all `_ms` columns measure elapsed milliseconds from destination selection. A blank timing means no event time was recorded. Zero is a measured value. The table omits absolute timestamps, routes, peer identifiers and free-text notes.

To regenerate the request counts and the minimum, median and maximum milestone times, run the following from this folder with Python 3. The output can be compared directly with the [recorded aggregate results](results.json). [Aggregation script](summarize.py)

```sh
python3 summarize.py measurements.csv
```
