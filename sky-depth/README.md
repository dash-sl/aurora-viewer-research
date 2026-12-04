# Skipping sky hidden by opaque geometry

**4 December 2026** · Intel UHD 770 and NVIDIA GeForce RTX 4070 Ti · Linux, Vulkan release build · Live grid test, three offline timing views and a separate ray-traced shadow check.

Aurora draws the main sky across the screen even when the depth prepass has already identified pixels covered by opaque geometry. Testing the sky against the existing depth buffer lets the GPU skip shading those pixels. Openings, cutouts and transparent materials can still show the sky behind them.

**Recommendation.** Submit this as a small change to the standard renderer across graphics presets wherever the main view already has opaque depth. The strongest frame-time result came from integrated graphics. On the UHD 770, the change saved **8.86 ms of sky GPU time** in the live grid test. In the controlled offline room, **whole-frame p95 improved by 1.199–1.462 ms across all five stock presets** on the UHD 770. The RTX 4070 Ti saved **0.127 ms of sky GPU time** in the live grid test, about 82% of that pass. Recovering GPU time on both cards is worthwhile for a change that keeps the same scene, lighting and render resolution.

## Live grid test

Stock Potato, 2560 × 1364 window, VSync off and no FPS cap. Each GPU used a fixed camera and alternated the original and depth-tested sky within one login. The two GPUs used different views. Each comparison is against the baseline on that card.

| GPU | Sky GPU time, original → depth-tested | Sky GPU time saved | Frame p95, original → depth-tested |
| --- | ---: | ---: | --- |
| Intel UHD 770 | 10.84 → 1.98 ms | **8.86 ms** | 238.66 → 223.36 ms |
| RTX 4070 Ti | 0.154 → 0.027 ms | **0.127 ms** | 2–3 ms bin in both modes |

Each sky-pass saving repeated in both adjacent comparisons. On Intel, submitted geometry varied from 1.76 to 2.58 million triangles across the four windows, so the whole-frame p95 also reflects changes in scene load. The NVIDIA histogram used 1 ms bins, so it could not resolve a smaller change in p95.

<details>
<summary>Timings for each live grid test window</summary>

| GPU | Window | Sky depth test | Frames sampled | Sky GPU (ms) | Total GPU (ms) | Frame p95 (ms) |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Intel UHD 770 | 1 | Off | 90 | 10.839 | 225.128 | 234.75 |
| Intel UHD 770 | 2 | On | 90 | 1.979 | 216.513 | 225.75 |
| Intel UHD 770 | 3 | Off | 89 | 10.839 | 231.774 | 242.57 |
| Intel UHD 770 | 4 | On | 90 | 1.979 | 212.137 | 220.97 |
| RTX 4070 Ti | 1 | On | 2,563 | 0.027 | 2.060 | 2–3 bin |
| RTX 4070 Ti | 2 | Off | 2,401 | 0.154 | 2.258 | 2–3 bin |
| RTX 4070 Ti | 3 | On | 2,569 | 0.027 | 2.055 | 2–3 bin |
| RTX 4070 Ti | 4 | Off | 2,412 | 0.154 | 2.255 | 2–3 bin |

</details>

## Offline test

Three fixed cameras looked across a room with sky visible through openings, at material panels backed by sky, and directly into open sky. All configurations used a 1280 × 720 window. Both GPUs ran Potato, Low, Medium, High and Deluxe with each preset’s default anti-aliasing. Two additional High configurations exercised a planar mirror on NVIDIA and 4× MSAA on Intel.

On Intel, Potato and Low used no anti-aliasing, Medium used FXAA, and High and Deluxe used SMAA. The UHD 770 Vulkan driver did not expose ray queries, so its Deluxe result measures the preset on hardware without that feature.

### Timings by preset and view

All times are milliseconds. Each before → after pair is the mean of two phases per mode. Positive savings mean faster with depth testing. The p95 result compares the change with the spread across phases. The open-sky draw change was inconclusive in all twelve configurations.

| GPU and preset | View | Sky GPU before → after | Sky saved | Total GPU saved | Frame p95 before → after | p95 saved | p95 result |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| UHD · Potato | Room | 1.455 → 0.111 | +1.344 | +1.271 | 32.002 → 30.803 | +1.199 | Faster |
| UHD · Potato | Panels | 1.448 → 1.053 | +0.395 | +0.384 | 13.243 → 12.890 | +0.353 | Faster |
| UHD · Potato | Open sky | 1.419 → 1.418 | +0.000 | +0.003 | 3.141 → 3.152 | -0.011 | Within variation |
| UHD · Low | Room | 1.459 → 0.111 | +1.348 | +1.359 | 32.535 → 31.073 | +1.462 | Faster |
| UHD · Low | Panels | 1.448 → 0.991 | +0.458 | +0.446 | 13.905 → 13.426 | +0.479 | Faster |
| UHD · Low | Open sky | 1.419 → 1.419 | +0.000 | +0.001 | 3.138 → 3.135 | +0.002 | Within variation |
| UHD · Medium | Room | 1.426 → 0.113 | +1.313 | +1.317 | 47.212 → 45.913 | +1.299 | Faster |
| UHD · Medium | Panels | 1.426 → 0.982 | +0.444 | +0.445 | 25.989 → 25.388 | +0.601 | Faster |
| UHD · Medium | Open sky | 1.465 → 1.468 | -0.003 | -0.005 | 9.979 → 9.904 | +0.075 | Within variation |
| UHD · High | Room | 1.426 → 0.114 | +1.312 | +1.358 | 71.343 → 70.030 | +1.313 | Faster |
| UHD · High | Panels | 1.426 → 0.984 | +0.442 | +0.474 | 38.047 → 37.517 | +0.530 | Faster |
| UHD · High | Open sky | 1.412 → 1.412 | +0.000 | +0.006 | 16.701 → 16.698 | +0.003 | Within variation |
| UHD · Deluxe | Room | 1.426 → 0.113 | +1.313 | +1.190 | 71.998 → 70.772 | +1.226 | Faster |
| UHD · Deluxe | Panels | 1.426 → 0.984 | +0.442 | +0.516 | 38.212 → 37.769 | +0.443 | Faster |
| UHD · Deluxe | Open sky | 1.412 → 1.412 | +0.000 | +0.029 | 16.844 → 16.884 | -0.040 | Within variation |
| UHD · High + 4× MSAA | Room | 1.435 → 0.124 | +1.311 | +1.285 | 72.332 → 70.946 | +1.386 | Faster |
| UHD · High + 4× MSAA | Panels | 1.435 → 1.061 | +0.374 | +0.377 | 37.505 → 37.116 | +0.388 | Faster |
| UHD · High + 4× MSAA | Open sky | 1.425 → 1.425 | +0.000 | +0.024 | 17.149 → 17.124 | +0.026 | Within variation |
| RTX · Potato | Room | 0.029 → 0.009 | +0.020 | +0.020 | 0.802 → 0.769 | +0.033 | Faster |
| RTX · Potato | Panels | 0.030 → 0.024 | +0.006 | +0.007 | 0.561 → 0.555 | +0.006 | Within variation |
| RTX · Potato | Open sky | 0.029 → 0.029 | +0.000 | +0.000 | 0.558 → 0.552 | +0.006 | Within variation |
| RTX · Low | Room | 0.030 → 0.010 | +0.020 | +0.016 | 0.827 → 0.791 | +0.036 | Faster |
| RTX · Low | Panels | 0.030 → 0.023 | +0.007 | +0.006 | 0.569 → 0.566 | +0.003 | Within variation |
| RTX · Low | Open sky | 0.029 → 0.029 | +0.000 | -0.004 | 0.584 → 0.595 | -0.010 | Within variation |
| RTX · Medium | Room | 0.035 → 0.019 | +0.016 | +0.048 | 1.279 → 1.258 | +0.020 | Within variation |
| RTX · Medium | Panels | 0.034 → 0.027 | +0.007 | +0.008 | 1.008 → 1.054 | -0.046 | Within variation |
| RTX · Medium | Open sky | 0.029 → 0.029 | +0.000 | +0.000 | 0.554 → 0.565 | -0.011 | Slower |
| RTX · High | Room | 0.030 → 0.015 | +0.016 | -0.003 | 2.200 → 2.134 | +0.066 | Within variation |
| RTX · High | Panels | 0.032 → 0.028 | +0.005 | -0.006 | 1.521 → 1.589 | -0.067 | Within variation |
| RTX · High | Open sky | 0.031 → 0.031 | +0.000 | +0.000 | 0.866 → 0.855 | +0.012 | Within variation |
| RTX · Deluxe | Room | 0.034 → 0.018 | +0.016 | +0.140 | 4.384 → 4.153 | +0.231 | Within variation |
| RTX · Deluxe | Panels | 0.034 → 0.028 | +0.006 | -0.012 | 2.597 → 2.639 | -0.042 | Slower |
| RTX · Deluxe | Open sky | 0.032 → 0.034 | -0.001 | -0.025 | 1.571 → 1.830 | -0.260 | Within variation |
| RTX · High + mirror | Room | 0.043 → 0.020 | +0.023 | +0.041 | 2.228 → 2.199 | +0.030 | Within variation |
| RTX · High + mirror | Panels | 0.032 → 0.025 | +0.007 | -0.025 | 1.532 → 1.784 | -0.252 | Within variation |
| RTX · High + mirror | Open sky | 0.030 → 0.030 | +0.000 | +0.000 | 0.850 → 0.863 | -0.013 | Within variation |

On Intel, all five stock presets showed the same pattern. The room saved **1.312–1.348 ms of sky GPU time** and **1.199–1.462 ms at frame p95**. The panels saved **0.395–0.458 ms of sky GPU time** and **0.353–0.601 ms at frame p95**. Both the sky draw and whole-frame p95 were within variation in open sky. The separate High + 4× MSAA run saved **1.386 ms at frame p95** in the room.

On NVIDIA, the sky pass got faster in the room and at the panels on every preset. Whole-frame effects were smaller. Room p95 improved by 0.033 ms on Potato and 0.036 ms on Low. Two views had small p95 increases beyond the within-session variation, 0.011 ms for Medium in open sky and 0.042 ms for Deluxe at the panels. The practical case on this card is the repeatable saving in GPU work, especially in views with substantial opaque coverage.

## Visible sky

Earlier offline image comparisons also used stock Potato on the UHD 770. All 145,494 sampled room pixels and all 75,933 pixels in the static outdoor crop containing sky and mask edges matched exactly with sky depth on and off. These were separate visual checks with different scenes and sampling from the timing study above.

The cameras included open sky beside opaque geometry, cutout lace, layered strand cards, tinted glass and a planar mirror. As a positive control, omitting the main sky draw changed the entire sampled region behind the tinted glass and zero pixels inside the opaque panel. Omitting only the mirror sky changed the entire sampled patch of reflected sky.

![Offline room and material panels beside masks showing where direct and reflected sky are visible](images/visible-sky.png)

The first column shows the ordinary offline view. The next two show pixels affected by omitting the main sky and the mirror sky, respectively. White marks a change larger than 8/255 beyond normal repeat variation. In the top row, the direct opening and its reflection appear in different columns.

With ordinary rendering restored, all twelve configurations preserved the direct opening, the sampled mirror patch and the sky-facing panel edges. Across the panel band the largest repeatable difference was **4/255** in any color channel, below the **8/255** threshold used for review.

## Ray-traced shadows on Deluxe (RT)

The RTX 4070 Ti preserved both sun and local-light shadows in a separate offline comparison of upstream `165069967` and the isolated sky-depth change `b2be6f7dd`. GPU logs confirmed that both builds traced sun shadows, local-light shadows and indirect light.

We identified shadowed pixels by setting sun-shadow intensity to zero or switching off traced shadows from the 64 local lamps. The table compares those pixels with normal lighting restored. Brightness is measured on a 0–255 scale.

| Shadow tested | Pixels compared | Median brightening with shadows suppressed | 95th-percentile difference with sky depth enabled |
| --- | ---: | ---: | ---: |
| Sun shadow beneath a pergola | 7,820 | 38.56 | 0.93 |
| Lamp shadows between seven walls | 51,249 | 39.80 | 1.00 |
| Sun shadow in a saved still photo | 8,103 | 35.56 | 0.00 |

Across three captures per build, the live shadow differences were within ordinary frame-to-frame variation. The saved photo used Deluxe’s 32 sampling rounds and showed zero brightness difference at the 95th percentile.

## Measurement notes

- The offline timing study used one launch per configuration and four timed phases per camera, in original / depth-tested / depth-tested / original order. Only complete one-second intervals after warm-up and before capture were included. The two diagnostic sky-omission frames came after timing.
- The GPU profiler can carry its last completed timestamp forward while waiting for readback. In every room and panel comparison, even the slowest depth-tested one-second sky interval was faster than the fastest baseline interval. Offline p95 was calculated independently from individual frame intervals. Variation here is the observed spread between phases in a session.
- The proposed production change is confined to the main sky draw. Aurora uses reverse-Z, with zero at the far plane. Where opaque depth is available, the sky passes at samples still at that clear value. Views without prepass depth can keep their existing sky path. The mirror was a visual check of reflected sky.
- The five stock Intel sessions used the reviewed fixture follow-up `e17c63336`. The NVIDIA sessions and Intel MSAA session used `6305395ca`. Both release builds used the same sky pipeline, camera positions and timed phase sequence. The follow-up changed capture handling and GPU timestamp sample accounting. Each speedup compares depth off and on within a single build.
- The timing measurements used upstream revision `99c141cb1947`. The current upstream renderer still uses an unconditional depth comparison for the main sky. [Measured upstream source](https://github.com/Aurora-Viewer/Aurora-Viewer/blob/99c141cb194740b5c84f0a191703b59a938bb21b/crates/aurora-render/src/renderer.rs) · [Upstream source checked on 4 December](https://github.com/Aurora-Viewer/Aurora-Viewer/blob/165069967107a2c0edbae7f9d31a5ae0ae955eac/crates/aurora-render/src/renderer.rs)
