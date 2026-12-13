# LLW transmit design

## Why test this path?

On the reference system, an upstream build created llw0 and supported wireless Camera, yet wireless Sidecar stayed black. The Mac accepted thousands of outgoing LLW packets while very little traffic came back. A working receive-heavy Camera session and a failing transmit-heavy Sidecar session suggested testing the unicast transmit path.

## From Ethernet to the firmware queue

1. Upstream builds plain IPv6 LLC/SNAP frames for LLW. The initial data header is 24 bytes. Eligible unicast traffic can later enter an aggregation path using QoS TID 0.
2. With the verified interface enabled and `-trmllw7` present, `trmBuildLLW` reserves two bytes before calling the existing builder. On success it shifts the payload backwards in memory from the end of the buffer, sets frame control byte 0 to `0x88` and writes QoS Control bytes `07 00`. The resulting header is 26 bytes with the normal ACK policy.
3. The patch preserves the existing source and destination, LLC/SNAP payload, IPv6 validation and sequence field. Multicast and normal AWDL framing stay on their original paths. Existing queue holds and peer scheduling still apply.
4. The TID 0 aggregation path expects `0x08` input. The experimental unicast frame takes the single-frame path, including the deferred peer path. The call requests EDCA_AC_VO. The explicit queue remains awdlCoexQueue, configured for IWX_MGMT_TID. Actual firmware voice priority has not been demonstrated.

## Telemetry

| IORegistry key | Interpretation |
|---|---|
| `TRMLLW7Enabled` | Driver selection at startup |
| `TRMLLW7Accepted` | Successful returns from the single-frame transmit call |
| `TRMLLW7Rejected` | Submission errors |
| `TRMLLW7OK` | Positive completion attributed to a tagged slot |
| `TRMLLW7Failed` | Negative completion attributed to a tagged slot |
| `TRMLLW7Unknown` | Reclaimed slot without an attributable result |

Read increments between two observations. Numeric keys can be absent until the first attempt and publication can lag. Counter resets or missing samples make a comparison uncertain. The slot attribution uses upstream ownership rules. A positive completion cannot establish what the iPad decoded.

## Limits of the experiment

The flag changes TID and aggregation together and may change rate selection. RC1 cannot establish which change fixed Sidecar. The existing sequence generator can produce gaps. Chained buffers are outside the experimental packet classifier. A full single-frame queue can end a peer drain pass early. Stress testing of that case, release ordering of timers, sleep, wake and shutdown remains open. The patch does not change UMI event publication or implement a dedicated TID 7 Block Ack session.
