# RC1 qualification record

**Scope.** One Intel AX210 desktop on macOS Tahoe 26.7.3 (25G342). The A/B experiment used a single R28A FIX1 binary and separate boots. R28C followed B on the same boot. The earlier interrupted Sidecar collection was repeated. Wi-Fi, AirDrop and Camera were recovered from the same B boot. Video duration was confirmed by the operator.

## Before and after

| Measurement | A · default | B · single-frame TID 7 |
|---|---:|---:|
| Wireless Camera | Passed, 36.9 s | Passed, 32.5 s |
| Sidecar observation window | 52.6 s | 88.3 s |
| Confirmed moving video | Black screen | 65.431 s |
| Incoming llw0 packets | 25 | 3,473 |
| Mean incoming llw0 packets/s | 0.48 | 39.34 |
| Outgoing llw0 packets | 11,784 | 6,584 |
| LLW7 accepted / positive | Disabled | 6,584 / 6,584 |
| SidecarRelay and SidecarDisplayAgent -401 lines | 10 | 0 |
| VTEncoderXPCService filter matches | 3 | 1 |

The rate uses the first network sample through the live measurement before closure. A ended before 60 seconds with a black screen. Ten -401 lines corresponded to two groups of messages. In B the RTCP timeout and encoder filter matches occurred before the operator reported moving video.

## Three follow-up sessions

| Session | Confirmed video | Accepted / positive | Mean incoming llw0 packets/s during confirmed video | -401 lines |
|---|---:|---:|---:|---:|
| Extended display | 614.072 s | 80,270 / 80,270 | 34.80 | 0 |
| Reconnect 1 | 68.267 s | 5,354 / 5,354 | 34.15 | 0 |
| Reconnect 2 | 64.109 s | 4,305 / 4,305 | 22.50 | 0 |

The three runs total 746.448 seconds of confirmed video. The 89,929 accepted submissions had 89,929 positive results and zero increments in rejected, failed or unknown counters. These driver deltas include session setup. The return rates in this table cover only the user-confirmed display intervals. Their denominator differs from the A/B table. All 694 sampled receive intervals advanced. Packet counts do not measure display frame rate. Channel 44 and firmware generation 1 remained constant in the samples. Each run had one encoder filter match and seven RTCP timeout filter matches before the operator's visibility marker. No repeated -401 cycle was observed.

## Build evidence

The tested native build passed the upstream suite, the OFF/ON queue tests, 5,844 builder round trips and the compiled and native 568-slot AWDL checks. The upstream LLW reference had 469 slots. The AWDL audit alone cannot prove LLW compatibility. Three pre-existing driver warnings cover one integer-to-pointer conversion and two power callback casts. No independent binary rebuild is claimed. The source review reconstructed all four changed files and checked the 182 selected upstream files.

## Remaining work

Repeat on independent machines and channels. Test cold starts, extended use, power transitions and Universal Control. Separate framing from aggregation in a future experiment. Keep experimental changes out of the RC1 reference.
