# Pilot · What happens before a teleport times out?

## 1. The problem

A stalled progress screen gives little indication of whether the destination is slow to respond or has never answered. Comparing successful and stalled handoffs can show which response first goes missing.

## 2. The test

The pilot covered 17 live-grid handoffs that required a fresh connection to the destination. The clock started at destination selection. The recorder tracked the setup acknowledgement, the movement request and confirmation of arrival. The comparison used arrival by 60 seconds, with recording continuing through any later timeout. Refusals before destination selection fell outside the pilot.

## 3. The findings

| Observation | 15 confirmed arrivals | 2 stalls |
| --- | --- | --- |
| Setup acknowledgement | 186–219 ms | None |
| Arrival confirmation | 369–443 ms | None by 60 s |
| Circuit timeout | None | About 100 s on both trips |

On both stalled trips, the viewer requested movement at about two seconds and first retried setup at about five seconds. The recorder saw no recognized destination traffic on either trip. It counted packets only after initial processing, so a silent socket and a packet rejected by the viewer would look the same.

The [pilot CSV](measurements.csv) gives each eligible trip and its outcome at 60 seconds. Timing columns use milliseconds from destination selection. A blank means that milestone was unobserved. `first_retry_ms` is the first setup resend.

## 4. What came next

The movement request preceded the first setup retry on both stalls. If the initial setup message was lost, resending it before movement might improve the chance of arrival. The [randomized retry comparison](../02-retry-ab-test/README.md) tested that prediction.
