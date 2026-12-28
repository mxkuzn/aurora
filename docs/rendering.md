# Rendering and notifications

[Home](../README.md) · [Per-theme shader timings](shader.csv)

All fourteen themes keep their animation durations, colors and geometry. The Niri shaders skip invisible pixels and limit expensive noise calculations to the dissolve edge. Noctalia's frame controller reuses surfaces when a lighting change leaves the display layout intact. Shortcut widgets cache the palette and skip repeated hover updates.

## What changed in testing

| Workload | Before | After |
|---|---:|---:|
| Opening effects, sum of median GPU batch times | 129.41 ms | 85.79 ms |
| Closing effects, sum of median GPU batch times | 200.46 ms | 103.57 ms |
| Noctalia CPU time for eight lighting updates | 9.895 s | 2.185 s |
| Noctalia idle CPU, one logical processor | 0.42% | 0.40% |
| Noctalia idle memory, proportional share | 287.3 MiB | 287.2 MiB |

The largest gains came during transitions. Idle use stayed about the same. In a separate live session, combined Niri and Noctalia memory rose from 110.9 to 126.2 MiB after reloading. The sample was too short to establish whether that increase persists across logins.

The shader test used Intel Iris Xe and an isolated EGL context. Each batch drew 110 frames at 1024 × 576 with a fixed seed. The table sums the median of three runs per effect across all themes. At 25 sampled positions per effect, the largest difference was one step in an 8-bit channel. These timings cover rendering work and driver overhead. They do not measure total compositor speed.

The Noctalia comparison used two headless Sway outputs at 2048 × 1152 with software rendering. Each variant ran twice in reverse order. The lighting test compressed eight updates into about 9.5 seconds. Idle samples lasted 20 seconds after six seconds of settling. Actual load depends on the display layout and applications.

## Notification flash

The Noctalia toast surface extends below the card. With blur and X-ray enabled on that layer, a brief vertical strip could appear over the window underneath. Aurora now excludes the notification layer from those effects while keeping the card translucent and preserving the screencast privacy rule.

To check the fix, place a static window behind the notification area and run the following with notifications enabled.

~~~sh
notify-send -e -t 1500 Aurora "Notification rendering test"
~~~

The card should appear and disappear without changing the window below it. On the test display, a horizontal sample below the card showed a 486-pixel-wide flash before the change and no changed columns in the repeat capture.
