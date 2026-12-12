# The reference reel: motion type against sound family, counted

Clustering: k-means (k=6) on six measured features of the audio in a +-300 ms window around each of the 72 motions - onset offset, length, brightness (centroid), spectral spread, prominence over the window's own median, and crest factor. Cluster names are descriptions of each cluster's own medians. A motion whose window holds no transient (prominence under 3 dB) is counted in the `no transient` column instead of being forced into a family.

## The families, as measured

| family | motions | median centroid | median length | median offset | median spread | median prominence |
|---|---|---|---|---|---|---|
| tail | 11 | 1871 Hz | 470 ms | +210 ms | 2387 Hz | 7.3 dB |
| knock | 8 | 2305 Hz | 110 ms | -265 ms | 2453 Hz | 8.9 dB |
| tick | 7 | 3661 Hz | 40 ms | +110 ms | 3803 Hz | 6.9 dB |
| knock_4 | 2 | 6068 Hz | 100 ms | -225 ms | 3451 Hz | 15.3 dB |
| tail_5 | 2 | 2372 Hz | 370 ms | +280 ms | 2745 Hz | 60.9 dB |
| tick_3 | 1 | 6176 Hz | 20 ms | -10 ms | 5101 Hz | 3.5 dB |

## The matrix: motion type x family

| motion type | n | tail | knock | tick | knock_4 | tail_5 | tick_3 | no transient | dominant | confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| appears | 19 | 1 | 0 | 1 | 0 | 1 | 0 | 16 | undetermined | 5% |
| leaves | 16 | 7 | 4 | 1 | 0 | 0 | 0 | 4 | undetermined | 44% |
| moves | 32 | 2 | 3 | 5 | 2 | 1 | 1 | 18 | undetermined | 16% |
| text | 5 | 1 | 1 | 0 | 0 | 0 | 0 | 3 | undetermined | 20% |

## Every motion, with the cluster it fell in

| # | t (s) | type | offset | length | centroid | family |
|---|---|---|---|---|---|---|
| 1 | 0.10 | appears | +250 ms | 40 ms | 1821 Hz | tail |
| 2 | 1.17 | appears | +190 ms | 600 ms | 2095 Hz | no transient |
| 3 | 2.73 | appears | +290 ms | 600 ms | 2317 Hz | no transient |
| 4 | 4.03 | leaves | +220 ms | 580 ms | 2254 Hz | tail |
| 5 | 5.27 | moves | +140 ms | 470 ms | 2769 Hz | no transient |
| 6 | 5.77 | moves | -60 ms | 170 ms | 3661 Hz | tick |
| 7 | 7.80 | leaves | -50 ms | 110 ms | 1167 Hz | no transient |
| 8 | 8.70 | moves | +80 ms | 600 ms | 1697 Hz | no transient |
| 9 | 9.03 | moves | -250 ms | 600 ms | 1697 Hz | no transient |
| 10 | 9.77 | appears | -200 ms | 70 ms | 5960 Hz | no transient |
| 11 | 10.40 | leaves | -290 ms | 220 ms | 2413 Hz | knock |
| 12 | 11.33 | appears | +120 ms | 600 ms | 2417 Hz | no transient |
| 13 | 12.53 | moves | -270 ms | 600 ms | 1380 Hz | no transient |
| 14 | 13.80 | text | +140 ms | 200 ms | 983 Hz | no transient |
| 15 | 14.63 | moves | -260 ms | 20 ms | 3153 Hz | knock |
| 16 | 16.57 | moves | -220 ms | 280 ms | 1770 Hz | no transient |
| 17 | 17.77 | leaves | -190 ms | 600 ms | 2457 Hz | no transient |
| 18 | 19.53 | moves | +90 ms | 600 ms | 1945 Hz | no transient |
| 19 | 20.90 | moves | +280 ms | 140 ms | 1771 Hz | tail_5 |
| 20 | 23.40 | moves | -120 ms | 590 ms | 1767 Hz | no transient |
| 21 | 25.00 | text | -270 ms | 220 ms | 1927 Hz | knock |
| 22 | 25.80 | leaves | -40 ms | 10 ms | 2226 Hz | knock |
| 23 | 27.77 | moves | +200 ms | 170 ms | 3094 Hz | tick |
| 24 | 29.60 | moves | -240 ms | 210 ms | 1589 Hz | knock |
| 25 | 30.30 | appears | -220 ms | 380 ms | 2441 Hz | no transient |
| 26 | 32.50 | text | +120 ms | 70 ms | 1876 Hz | tail |
| 27 | 33.33 | text | +130 ms | 90 ms | 2384 Hz | no transient |
| 28 | 33.73 | leaves | -270 ms | 90 ms | 2384 Hz | knock |
| 29 | 34.23 | appears | +30 ms | 90 ms | 5530 Hz | tick |
| 30 | 35.77 | appears | +170 ms | 410 ms | 3037 Hz | no transient |
| 31 | 37.50 | moves | +190 ms | 600 ms | 1838 Hz | no transient |
| 32 | 39.00 | moves | -260 ms | 100 ms | 6535 Hz | knock_4 |
| 33 | 40.60 | leaves | +150 ms | 600 ms | 2516 Hz | no transient |
| 34 | 41.67 | moves | +260 ms | 20 ms | 7474 Hz | no transient |
| 35 | 42.20 | moves | -270 ms | 20 ms | 7474 Hz | no transient |
| 36 | 42.87 | moves | +230 ms | 30 ms | 2805 Hz | tick |
| 37 | 44.13 | leaves | +210 ms | 470 ms | 1825 Hz | tail |
| 38 | 45.50 | appears | +80 ms | 470 ms | 2430 Hz | no transient |
| 39 | 46.40 | leaves | +190 ms | 280 ms | 2075 Hz | tail |
| 40 | 47.57 | moves | +220 ms | 350 ms | 3460 Hz | no transient |
| 41 | 48.50 | moves | +130 ms | 510 ms | 2400 Hz | no transient |
| 42 | 49.90 | moves | +110 ms | 20 ms | 6210 Hz | tick |
| 43 | 50.37 | leaves | +250 ms | 40 ms | 1785 Hz | tail |
| 44 | 52.20 | moves | +200 ms | 440 ms | 1667 Hz | tail |
| 45 | 53.73 | leaves | -240 ms | 170 ms | 3701 Hz | no transient |
| 46 | 56.00 | leaves | +220 ms | 600 ms | 2784 Hz | tail |
| 47 | 57.73 | moves | -180 ms | 270 ms | 1729 Hz | no transient |
| 48 | 58.33 | text | -10 ms | 220 ms | 3770 Hz | no transient |
| 49 | 59.00 | moves | +210 ms | 20 ms | 6174 Hz | tick |
| 50 | 59.73 | appears | +160 ms | 600 ms | 2577 Hz | no transient |
| 51 | 60.50 | appears | +170 ms | 600 ms | 1014 Hz | no transient |
| 52 | 60.87 | moves | -200 ms | 600 ms | 1014 Hz | no transient |
| 53 | 61.20 | appears | +200 ms | 600 ms | 1291 Hz | no transient |
| 54 | 61.57 | appears | -170 ms | 600 ms | 1291 Hz | no transient |
| 55 | 62.70 | moves | -190 ms | 100 ms | 5600 Hz | knock_4 |
| 56 | 64.67 | leaves | -160 ms | 120 ms | 2482 Hz | knock |
| 57 | 66.00 | appears | -280 ms | 350 ms | 2876 Hz | no transient |
| 58 | 66.67 | appears | +280 ms | 600 ms | 2973 Hz | tail_5 |
| 59 | 67.90 | leaves | +150 ms | 600 ms | 1871 Hz | tail |
| 60 | 68.77 | appears | +280 ms | 70 ms | 1995 Hz | no transient |
| 61 | 69.70 | moves | +100 ms | 480 ms | 1756 Hz | no transient |
| 62 | 70.50 | leaves | +280 ms | 600 ms | 3057 Hz | tail |
| 63 | 72.13 | appears | -70 ms | 60 ms | 4409 Hz | no transient |
| 64 | 72.97 | appears | -250 ms | 600 ms | 2072 Hz | no transient |
| 65 | 74.27 | moves | +90 ms | 600 ms | 1836 Hz | tail |
| 66 | 76.17 | moves | +150 ms | 390 ms | 2041 Hz | no transient |
| 67 | 78.37 | moves | -280 ms | 100 ms | 1615 Hz | knock |
| 68 | 79.70 | moves | -200 ms | 240 ms | 1631 Hz | no transient |
| 69 | 80.70 | moves | -300 ms | 600 ms | 1871 Hz | no transient |
| 70 | 81.90 | appears | -20 ms | 20 ms | 3475 Hz | no transient |
| 71 | 83.37 | moves | -10 ms | 20 ms | 6176 Hz | tick_3 |
| 72 | 83.87 | leaves | -40 ms | 40 ms | 3540 Hz | tick |

## From the six clusters to the five families in the table

The clustering found six groups holding 31 transients; `sound/motion_sound.json` carries five families holding the same
31, because two of the six were the same shape measured on very few motions:

| cluster | motions | family in the table |
|---|---|---|
| tail | 11 | **tail** (11) |
| knock | 8 | **knock** (8) |
| tick | 7 | **tick** (8, with tick_3 folded in) |
| tick_3 | 1 | **tick** - 20 ms, 6176 Hz: the same short high click, one motion |
| knock_4 | 2 | **crack** (2) - 100 ms but 6067 Hz, twice as bright as knock |
| tail_5 | 2 | **impact** (2) - 370 ms and the loudest transient in the reel (60.9 dB over its window) |

The measured transient levels across those five, taken at each onset: tick +0.4, knock -2.4, crack **-4.2**, tail +0.1,
impact +2.0 dBFS. The table's comment used to say the range was -2.4..+2.0; the real range is **-4.2..+2.0**.
