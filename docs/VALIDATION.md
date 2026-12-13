# A/B protocol

Use the same build, companion kexts, devices, access point and location for both arms. Disconnect USB cables from the phone and tablet. Keep the system awake. Record changes in channel and firmware generation. Run Camera before Sidecar so that Sidecar retries cannot contaminate the control.

## Confirm the running build

```sh
sw_vers -buildVersion
kmutil showloaded | grep -i ForbiddenItlwm
sysctl -n kern.bootargs
ioreg -l -w0 | grep -E '"(ItlwmAWDLBuildCheck|TRMLLW7Enabled|TRMLLW7Accepted|TRMLLW7OK|TRMLLW7Rejected|TRMLLW7Failed|TRMLLW7Unknown|ITLAWDLCoexFirmwareGeneration|ITLAWDLCoexChannel)"'
netstat -ibn | grep -E '^(llw0|awdl0)[* ]'
```

Check the loaded UUID against your local identity.json. Expect one matching driver and a verified build. Mode A requires `TRMLLW7Enabled = No`. Mode B requires `Yes`. A missing property is inconclusive. Keep your full boot arguments and terminal output private.

## Run each arm after a fresh boot

1. Confirm normal Wi-Fi. Transfer a file by AirDrop from the Mac to the iPhone and back. Stop on any regression.
2. Use the iPhone as a wireless camera for at least 30 seconds. Verify moving video. Close the camera application and wait at least ten seconds.
3. Record the counters and time immediately before starting wireless Sidecar. Start a timer at the first visible moving frame. Move a window or play local video for at least 60 seconds. Record any black screen, freeze or disconnect.
4. Before closing the session, repeat the measurements. Use the llw0 Link row. Subtract the initial Ipkts from the final Ipkts and divide by the elapsed network observation time. Do the same for Opkts. Separate the connection setup interval from visible video time.
5. Check the same interval in Console for SidecarRelay and SidecarDisplayAgent messages containing -401. Record availability of logs separately. If no rows are readable, mark the result unknown. Record RTCP and encoder messages with their timing relative to the first visible frame. Text matches alone cannot diagnose a failed encoder.
6. In B, confirm that both TRMLLW7Accepted and TRMLLW7OK increased during Sidecar. Missing evidence makes the transport test inconclusive. Check Rejected, Failed, Unknown and firmware generation. Do not equate aggregate Block Ack totals with LLW delivery.
7. For stability, run Sidecar for ten minutes, disconnect, then reconnect twice for at least one minute each. Check Camera and AirDrop again if a regression is suspected.

## Reporting

Include the exact OS build, adapter, release tag, observed enabled state, camera result, moving video duration, reconnect count, counter increments and whether -401 recurred. Report a manual confirmation as a manual confirmation. Never post raw IORegistry dumps, full logs, EFI archives, device identifiers, Apple account information or network addresses.
