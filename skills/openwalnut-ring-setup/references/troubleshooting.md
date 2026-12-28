# First unresolved cause

Read the innermost useful error and which stage failed. Match a diagnostic below. If evidence conflicts, verify the actual local state first. A generic install code, return code or absent sensor value does not prove a specific failure.

| Evidence | Recovery and recheck |
|---|---|
| Wrong machine, SSH, cloud, simulator, WSL | Locate the supported host and device. Continue permitted offline work. Provide a handoff containing target, approved source revision, last successful check and exact next command. No remote radio assumptions. |
| Git 404, SSO, publickey, 403 | Check exact owner and SDK link. Have user authorize OpenWalnut access and SSO in official UI, verify selected alias or HTTPS login without displaying credentials. Do not change global Git settings or use unofficial mirrors. |
| Timeout, proxy or CA | Distinguish Git, Flutter storage, Maven, npm, Pods and NuGet endpoints. Follow approved proxy/CA policy, verify cache completeness or retry a safe download once. Never disable TLS or log secrets. |
| Tool exists but version differs | Check IDE-selected path, Rosetta, JDK used by Gradle, project SDK pins, PATH shadowing and shell architecture. Use session-local paths. Do not downgrade other projects. |
| Multiple phones, Android unauthorized/offline | Offer redacted model choices. Unlock chosen device, verify data cable, USB debugging and trust. Check ADB state and target ABI again. Avoid restarting shared ADB unless authorized. |
| iOS unavailable, paired but unusable | Verify Finder visibility, Mac accessory permission, trust, cable, Developer Mode, Xcode Devices and Simulators, eligible destination and matching iOS support. For an OS mismatch check Xcode support before upgrades. Paired is insufficient. |
| Multiple teams or invalid profile | Verify the selected team in Xcode, app ID and phone. Respect Personal Team preference. A valid certificate alone does not identify a permitted team. Keep app ID stable unless a real conflict requires a new one. |
| MIInstallerErrorDomain code 13 with “maximum number of installed apps using a free developer profile” | Build succeeded if there is a valid app product. Installation is blocked by device free-profile quota. Keep team and Bundle ID. Do not clean builds, delete profiles or switch accounts. Show only redacted candidate names, explain app data loss. Let the user choose and delete one unused free-signed app, or use another authorized device. Removing an icon from the home screen is insufficient. Never auto-delete a test runner. After confirmation retry install and launch. |
| Code 13 or integrity error without that text | Inspect nested cause. Check signature, entitlements, provisioning, embedded frameworks, conflicting installed app. Do not diagnose quota from the number alone. |
| Duplicate framework, device slice, dlopen | Check host SDK family, revision and archive extraction. Inspect Mach-O slices, Embed & Sign vs link-only and duplicate Protobuf. For Windows verify x64, runtime, full publish folder, owvrcore.dll. |
| Gradle artifact missing | Check complete local repo and relative URI, Google, Maven Central, Flutter engine storage and real wrapper/JDK. Do not use a random AAR. Flutter AGP 8 may require universal_ble's scoped Kotlin fix. |
| RN module null | Verify native rebuild, correct bridge, registration, target membership and module name. Expo Go cannot load it. |
| Empty scan | Confirm powered radio, app permissions, Android OS-specific settings, foreground UI, wake ring, disconnect ChipletRing or other phone/desktop clients. Retry after 15 seconds. Reconnect only to a saved selection for this host. |
| Connected with empty values | Wait for refresh/details and state, verify same account. Check charging, fit and capabilities. Record no_data or unsupported only with evidence. No factory reset. |
| Stuck mic or missing audio | Stop and inspect status first. Read the acceptance instructions. Only a separate informed action can authorize touch-mode replacement and device restart. |
| Insufficient rights or storage | Use user-writable work/cache directories or approved IT install, retry only the failed step. Do not purge shared caches or apps. |

Undo only changes made in this run. Show a scoped diff, preserve existing locks, signing edits and working files. If changes overlap, provide a patch for review rather than reset. Never delete SDK checkouts or downgrade shared software automatically.
