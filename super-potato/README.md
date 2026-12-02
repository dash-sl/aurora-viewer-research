# Super-Potato

**1–2 December 2026** · Six offline scenes and Market Quay · Intel UHD 770, i9-14900K, 64 GB RAM · Linux, Vulkan release build · 1920 × 1080 output, uncapped, VSync off.

| Preset setting | Potato | Super-Potato |
| --- | --- | --- |
| 3D world in the baseline runs | 1920 × 1080 | 960 × 540 |
| UI and HUD | 1920 × 1080 | 1920 × 1080 |

Both presets used the original meshes and authored LODs, 64 m draw distance, eight local lights, three full-detail avatars and a 512 px object-texture cap. Shadows, ambient occlusion and reflections were off.

## Market Quay

16,016 market objects, 23 mesh prototypes, 21 materials and 20 scene images. Same camera route with zero or 24 added shoppers. Median of three runs per setting, frames 841–1320.

![Market Quay FPS for Potato non-FG and Super-potato non-FG alongside their FG runs](images/market-fps-comparison.png)

![Market Quay p95 frame intervals for Potato non-FG and Super-potato non-FG alongside their FG runs](images/market-pacing-comparison.png)

### Market Quay with 24 shoppers

| Preset and world resolution | Non-FG rendered FPS | FG rendered FPS | FG rendered + generated FPS |
| --- | ---: | ---: | ---: |
| Potato, native 1080p | 12.57 | 8.04 | 16.09 |
| Super-potato, simple 540p | 29.60 | 17.49 | 34.99 |
| Potato, FSR Performance 540p | — | 14.88 | 29.75 |
| Super-potato, FSR Performance 540p | 22.40 | 14.83 | 29.66 |
| Potato, FSR Ultra Performance 360p | — | 19.08 | 38.15 |
| Super-potato, FSR Ultra Performance 360p | 30.80 | 19.12 | 38.24 |
| Super-potato, simple 540p, 200k avatar cap | 26.20 | 16.27 | 32.53 |

FG means frame generation. The last column counts frames submitted to the compositor. Physical display timing and input latency are still unmeasured. Dashes mark the two Potato modes with no non-FG market run.

The 27 non-FG runs used upstream base `9c1e5f3b3531`. The 39 FG runs included upstream `95a511921a6a`, with foliage and pacing changes. Native and simple upscale also added TAA for FG. Performance and Ultra Performance kept the same FSR upscaling settings across builds, giving the closest comparisons.

### Findings so far

- **World resolution.** In the crowded market the non-FG object pass took 62.64 ms at native 1080p and 21.69 ms at simple 540p. In the shop, manually setting Potato to 50% reproduced Super-potato within 0.03 FPS. With FG and the same FSR quality in the market, the presets were within 0.05 rendered FPS.
- **Upscaling.** On the UHD 770, simple 540p is a useful starting point. At that resolution it rendered the crowded market faster than FSR Performance, and FSR Performance made the shop sign easier to read. Dropping to FSR Ultra Performance at 360p gave the highest non-FG average in the crowded market, 30.80 FPS, but its p95 was still 36.06 ms. A steady 30 FPS allows 33.3 ms per frame.
- **Frame generation.** Leave FG off for Super-potato on the UHD 770 in this scene. At FSR Performance, the presenter submitted a generated frame about 0.70 ms after a real one, then took 66.70 ms to submit the next real frame. At Ultra Performance those gaps were 0.67 and 51.57 ms. The higher submitted FPS came with fewer real frames and uneven spacing in both modes.
- **Avatar detail.** The market had eight shoppers each at 30,690, 84,018 and 175,442 measured complexity. Raising the cap from 35k to 200k removed 16 silhouettes. In simple 540p non-FG the object pass rose from 21.69 to 25.49 ms and p95 from 37.56 to 41.10 ms. The full-detail limit stayed at three.

## Six-scene frame rates and frame times

![Average FPS on Potato and Super-Potato across six scenes](images/potato-super-potato-fps.png)

![95th-percentile frame times on Potato and Super-Potato across six scenes](images/potato-super-potato-frame-times.png)

| Textured shop | World resolution | Average FPS | p95 frame time |
| --- | ---: | ---: | ---: |
| Potato | 1920 × 1080 | 12.33 | 82.79 ms |
| Potato, manual 50% scale control | 960 × 540 | 35.75 | 28.51 ms |
| Super-Potato, simple upscale | 960 × 540 | 35.78 | 28.51 ms |
| Super-Potato, FSR Performance | 960 × 540 | 26.00 | 39.20 ms |
| Super-Potato, FSR Ultra Performance | 640 × 360 | 38.99 | 26.25 ms |

- In the shop, Potato at 50% scale matched Super-Potato to within 0.03 FPS.
- The crowd scene had 24 nearby avatars, hair, transparency and 800 streaming shapes. Simple upscaling averaged 30.00 FPS with a p95 of 37.28 ms, above the 33.3 ms target.
- Dense attachments averaged 21.56 FPS with simple upscaling and 20.56 FPS with Ultra Performance. One run per mode.

### Sign detail

![Matched crops of the textured shop sign in all four modes](images/shop-sign-comparison.jpg)

At 960 × 540 input, small text was clearer with FSR 3.1 Performance. GPU time for the whole post-processing group was 2.29 ms with simple upscaling and 15.14 ms with FSR Performance.

## Texture memory and traffic

The shop used 23 photographic materials with three 2048 × 2048 maps each (base color, normal and packed occlusion/roughness/metallic), plus a 2K sign. All 70 JPEG 2000 images went through the viewer’s fetch, decode and GPU upload path. Material descriptors were preloaded. The local server shared 40 Mbit/s across requests with 60 ms delay per request. [Material source and license](https://polyhaven.com/license)

| Object-texture cap | Cold transfer | Peak sampled viewer-wide texture memory |
| --- | ---: | ---: |
| 512 px | 12.37 MB | 59 MiB |
| 1024 px | 12.37 MB | 216 MiB |
| 2048 px | 63.64 MB | 852 MiB |

At the default 512 px cap, repeat visits with a warm disk cache transferred zero texture bytes on both presets. In a separate run with a 2048 px cap and a 256 MiB streaming budget, texture memory peaked at 641 MiB and settled at 193 MiB.

## Other comparisons

| Scene | Change | Result |
| --- | --- | --- |
| Static plaza, unmodified upstream | World resolution from 1080p to 540p | Object pass from 18.00 to 5.45 ms. Terrain and sky from 11.79 to 3.31 ms. |
| Midnight shop, 67% scale | Eight, two and zero local lights | 27.3, 28.7 and 29.5 FPS respectively. The room was visibly darker with two lights. |
| Doorway, 50% scale | Existing two-pass reverse-Z Hi-Z culling on and off | 43.17 FPS on, 43.61 FPS off. |
| Crowd, 50% scale | Full-detail avatar limit from three to one | p95 from 37.39 to 36.72 ms. |

## Six-scene measurement notes

- Same frame-indexed camera path, fresh viewer profiles and warm driver shader cache. Frames 361–840 cover two circuits. FPS uses elapsed time across all 480 frame intervals. The p95 includes presentation time.
- Graphs show the median and range across three runs. Dense attachments had one run per mode. Ultra Performance had one run per scene outside the textured shop.
- Local branch `research/super-potato`, upstream base `9c1e5f3b3531`. A shop spot check at `58626f5229be` reproduced all four plotted FPS values within 1%. Full check at `60fd5ab110f7` completed with 13,428 tests passing and 70 ignored.

## Next performance tests

1. **World scale and upscaling cost.** Compare simple upscaling and FSR at the same 360p input, alongside the 540p reference. Record object-pass time, post-processing time, p95 and the same shop-sign crop. This tests how much the smaller image saves and what it costs in readability.
2. **FG on a faster iGPU and a discrete GPU.** Start on Windows with the UHD 770 to get a same-hardware reference for the Linux results. Then repeat the crowded route on a faster iGPU and a discrete GPU. Keep the Windows build, viewer revision, camera route and FSR quality fixed across the FG on/off runs, and record each GPU driver version. Record the base rendered FPS on each device. Include a setting that already holds around 60 rendered FPS, which AMD recommends for FSR 3.1 before enabling FG. Check displayed frame intervals, input latency and interpolation artifacts during camera turns. A faster GPU may make FG useful if it can keep up with rendering and space the extra frames evenly. [AMD FSR 3.1 guidance](https://gpuopen.com/learn/amd_fsr_3_1_release/)
3. **FG pacing on the UHD 770.** The Vulkan log reported one graphics queue shared by rendering and presentation. Time interpolation and the waits for presentation separately. Compare the long submission gaps with actual display timing before attributing them to the shared queue.
4. **Avatar impostors.** At the 200k cap, compare the current avatar policy with impostors for the distant high-complexity shoppers. Keep the outfits, camera and three full-detail slots fixed. Check object-pass time and p95 alongside the appearance of the nearest shoppers.

## Comparable hardware

Only the UHD 770 ran the Market Quay route. These are approximate PassMark G3D Mark averages, rounded to the nearest ten. They give a hardware reference for the preset. Aurora Vulkan FPS and frame-generation pacing on the other devices are still open. [PassMark GPU rankings](https://www.videocardbenchmark.net/mid_range_gpus.html)

| GPU | Type | G3D Mark |
| --- | --- | ---: |
| Intel UHD Graphics 770 | Tested desktop iGPU | 1,910 |
| AMD Radeon R7 450 | Desktop card | 1,880 |
| NVIDIA GeForce GTX 645 | Desktop card | 1,880 |
| AMD Radeon Vega 8 in Ryzen 3 3200GE | Desktop iGPU | 1,910 |
| AMD Radeon Graphics in Ryzen 5 4600U | Laptop iGPU | 1,890 |
| Intel Iris Pro Graphics 580 | iGPU | 1,970 |

All six GPUs support Vulkan with a compatible driver. For Windows, Intel documents Vulkan for its graphics drivers, AMD lists desktop and mobile Ryzen Vega in its Vulkan release notes, and NVIDIA lists the GTX 645 in its Windows Vulkan driver. Dell supplies a model-specific Windows driver for the OEM R7 450. Aurora launch, rendered FPS and FG pacing on Windows are still open for all six. [Intel API support](https://www.intel.com/content/www/us/en/support/articles/000005524/graphics.html) · [AMD Windows Vulkan driver](https://www.amd.com/en/resources/support-articles/release-notes/RN-RAD-WIN-22-1-2-VULKAN-1-3.html) · [NVIDIA Windows Vulkan driver](https://www.nvidia.com/download/driverResults.aspx/99512/en-us/) · [Dell R7 450 driver](https://www.dell.com/support/home/en-us/drivers/driversdetails?driverid=gkf44)

The desktop GTX 1060 6 GB scores around 10,000 on the same benchmark, roughly five times the UHD 770 score. [PassMark GTX 1060 comparison](https://www.videocardbenchmark.net/compare/4473vs3548/Intel-UHD-Graphics-770-vs-GeForce-GTX-1060)

## Open items

- Live-grid frame times and texture residency while stationary, turning the camera and arriving by teleport.
- Time to first readable sign. The standalone streaming fixture logs aggregate texture completion. Individual sign detail was checked from captures.
- GPU cost of opaque attachments at fixed resolution. Texture priority and per-frame upload cost during arrivals.
- Recovery edge case: repeated GPU loss during photo quality can reapply the photo boost if the settings backup fails.
