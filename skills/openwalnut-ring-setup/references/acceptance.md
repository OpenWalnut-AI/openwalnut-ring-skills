# Evidence and checkpoints

[Feature flows](https://docs.openwalnut.ai/docs/voice-ring/features) · [Device checks](https://docs.openwalnut.ai/docs/voice-ring/device-checklist)

## Minimum verification

Use a single test account and a single current BLE owner. A demo, an existing app and an offline build have distinct pass criteria. For integration verify that the selected host actually imports/links the matching SDK and opens a session. For a desktop demo launch the actual bundle, not just its CLI. Only mark a step passed with direct observation or explicit user confirmation of that step.

1. Confirm fresh build artifact and correct destination, install on mobile and launch. Verify UI stays alive and the SDK session opens. Subscribe before scanning. Wait for the opened callback. Serialize normal commands, handle errors, allow stopping an active operation.
2. Ask the user to disconnect ChipletRing or other clients if connected. Have the user choose Scan, request BLE via prepare, scan and wait for found events up to 15 seconds. Deduplicate by opaque id. Never auto-select by RSSI, name or remembered identifier on another platform. Let the user choose the actual ring. Observe scanStopped/scanError.
3. Connect with that found ID, check connected true and verify a fresh device read using refresh and details. Check battery or valid charging code (101 charging, 102 full), firmware or a credible hardware field without retaining the values. A null read is not proof. Exercise disconnect and reconnect with the same account and selection after prepare. Check state and fresh read again. Never use forget or reset to test reconnect.
4. Stop active work and close when appropriate. For ongoing requested usage leave the idle app connected if desired. Close before account change. Keep accounts separate. No credential, BLE encryption or cloud service is supplied by this workflow. Do not relay raw BLE, recordings, biometrics, screenshots, paths or logs.

## Optional, separately consented checks

- Run the demo connection-only suite after checking its scope. Before a full suite explain which measurements, histories and device changes it triggers and obtain consent. Wear the ring off the charger. Stop on timeout, disconnect or failed stop as the host requires. Acknowledgement alone cannot pass a measurement. Observe a final valid reading. Do not layer retries over the built-in suite. No data for sleep/history is distinct from hardware unsupported. Temperature is optional on models without that sensor. Never infer its absence from one empty response.
- For gesture checks ask for one touch, pinch and tilt separately. Verify the matching event and then that stopping prevents events. Restore any user-approved LED changes. Do not invoke OS HID remapping, resets, clearing or persistent shortcuts by default.
- For each recording seek explicit consent, preserve a visible recording indicator, snapshot clip IDs locally, speak five seconds, stop, wait for idle and identify a new playable clip. The user verifies the sound. Do not replay a previous file or double-toggle autoplay. Stop if interrupted and check clips privately. For recovery explain that resetHold or recoverRecording restarts the ring and changes its touch mode. Obtain separate consent. Check idle, capabilities and reconnection before a newly consented recording. Never send audio.
- For full QA follow the guide for denied access, reconnection, early stops and export. Do not switch off system radios without user action. Do not equate browser fixtures or desktop smoke checks with hardware verification.

## Status only

Keep a local checkpoint in a new user-approved private file outside version control, or provide a compact chat handoff if files are unavailable. Save target, mode, verified SDK revision, host OS/arch, selected non-sensitive tool versions, observed statuses and first blocker. Keep any local diff separately. Do not save account, Team ID, device ID, paths, keys or raw results. On resumption compare the actual revision, host, destination and diff. Invalidate dependent checks on change. Never treat an old checkpoint as approval.

Produce a small separate JSON object for scripts/result.py on stdin. Do not feed vendor exports directly. Example for an install blocker:

```json
{"target":"ios","mode":"demo","checks":{"source":"pass","build":"pass","install":"blocked"}}
```

Modes: build, offline, prebuilt (Windows only), demo, integrate. Statuses: pass, fail, blocked, skipped, no_data, unsupported, unknown. Checks: source, build, linked, install, launch, session, scan, connected, read, reconnect, voice, gesture, measurement. Use linked only for actual host wiring. Set source pass after checking source and version. Use read pass after fresh reads. Use reconnect pass only after reconnect and repeat read. For offline checks require a real offline session. If only compiled, use build. A prebuilt demo does not certify the SDK in a host project.

Run `python3 -I "<SKILL>/scripts/result.py" < summary.json` with a POSIX shell or `Get-Content -Raw .\summary.json | py -3 -I "<SKILL>/scripts/result.py"` in PowerShell. The reducer checks self-reported statuses only. Its exit code validates input, not success. Inspect scopeComplete, deviceVerified and hostIntegrationVerified separately. Optional failures never count as passed features, even when basic installation works. If a user explicitly requires voice, gestures or measurement, do not declare the requested work complete until those checks pass. Keep vendor JSON private and verify its redaction before any authorized sharing.
