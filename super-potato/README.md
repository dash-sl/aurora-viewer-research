# Super-Potato

**1 December 2026** · Six offline scenes · Intel UHD 770, i9-14900K, 64 GB RAM · Linux, Vulkan release build · 1920 × 1080 output, uncapped, VSync off.

| Preset setting | Potato | Super-Potato |
| --- | --- | --- |
| 3D world in the baseline runs | 1920 × 1080 | 960 × 540 |
| UI and HUD | 1920 × 1080 | 1920 × 1080 |

Both presets used the original meshes and authored LODs, 64 m draw distance, eight local lights, three full-detail avatars and a 512 px object-texture cap. Shadows, ambient occlusion and reflections were off.

## Frame rates and frame times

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

## Measurement notes

- Same frame-indexed camera path, fresh viewer profiles and warm driver shader cache. Frames 361–840 cover two circuits. FPS uses elapsed time across all 480 frame intervals. The p95 includes presentation time.
- Graphs show the median and range across three runs. Dense attachments had one run per mode. Ultra Performance had one run per scene outside the textured shop.
- Local branch `research/super-potato`, upstream base `9c1e5f3b3531`. A shop spot check at `58626f5229be` reproduced all four plotted FPS values within 1%. Full check at `60fd5ab110f7` completed with 13,428 tests passing and 70 ignored.

## Open items

- Live-grid frame times and texture residency while stationary, turning the camera and arriving by teleport.
- Time to first readable sign. The standalone streaming fixture logs aggregate texture completion. Individual sign detail was checked from captures.
- GPU cost of opaque attachments at fixed resolution. Texture priority and per-frame upload cost during arrivals.
- Recovery edge case: repeated GPU loss during photo quality can reapply the photo boost if the settings backup fails.
