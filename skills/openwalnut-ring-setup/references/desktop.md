# Native desktop recipes

[Native API](https://docs.openwalnut.ai/docs/voice-ring/desktop-api) · Keep the QuickJS license with distributed binaries. Native desktop SDKs require no Flutter installation. The overview cites offline session validation on Apple Silicon and Windows x64. Treat BLE, audio and gestures as physical tests. Never assume a remote machine can use a local radio.

## macOS · macos

[Guide](https://docs.openwalnut.ai/docs/voice-ring/macos) · [Source](https://github.com/OpenWalnut-AI/openwalnut-voice-ring-macos)

- Require macOS 12+ on Apple Silicon or Intel, Swift 5.9+ and matching developer tools. Check `swift --version`, selected tools and available slices. Inspect Package.swift, VoiceRingCore.xcframework and linked resources. SwiftPM dependency access may need a network or prefilled caches.
- In the repository root, review then run `swift test` for tests. For an offline CLI session use `./build.sh` then `.build/release/ring-demo state clips` and keep output private. Use the provided build script to embed the Bluetooth usage text. Check successful state separately from test process exit.
- For the interactive demo review then run `./build-desktop.sh`, verify the resulting bundle and `open "artifacts/OpenWalnut Voice Ring Native.app"`. The local demo uses ad hoc signing. For a requested universal build use the script's `--arch arm64 --arch x86_64` options. Do not bypass Gatekeeper.
- For an existing app add the pinned local package or repository with a specific revision and choose product VoiceRing. Keep the matching static core, CoreBluetooth and AVFoundation. Include NSBluetoothAlwaysUsageDescription. For sandboxed apps verify com.apple.security.device.bluetooth for Debug and Release. Have the user initiate Scan to trigger permission. Use one Ring instance and stop streams before close. Verify from the actual bundle.

## Windows · windows

[Guide](https://docs.openwalnut.ai/docs/voice-ring/windows) · [Source](https://github.com/OpenWalnut-AI/openwalnut-voice-ring-windows) · [Builds](https://github.com/OpenWalnut-AI/openwalnut-voice-ring-windows/actions/workflows/windows.yml)

- Require Windows 10 2004 (build 19041) or later or Windows 11, x64 and an available BLE adapter. Native ARM64 support is not established. Never claim support via emulation. Distinguish a user wanting to try a signed/trusted artifact from a developer integrating the SDK.
- Prebuilt demo: confirm a successful official workflow run at the selected revision, expected artifact and trust policy. Extract OpenWalnut-Voice-Ring-Windows-Native-x64.zip to a fresh directory, keep all dependencies and run OpenWalnutVoiceRingDemo.exe from there. The runtime is included. The outer Actions artifact is OpenWalnut-Voice-Ring-Windows. Do not confuse its nested native ZIP with the CLI folder. Never disable OS security prompts. If an artifact expired, offer a source build with access.
- Source: use .NET 8 SDK. Inspect global.json and project files. From the root use `dotnet run --project Demo -- --test` for an offline check and verify “Offline session passed”. Use `dotnet run --project DesktopDemo` for the UI. For CLI JSON arguments use PowerShell 7.3+ or the UI. A WPF IDE workflow may need the .NET desktop workload.
- Existing host: use the matching local NuGet package at the exact version in the verified artifact, or reference VoiceRing/VoiceRing.csproj. When explicitly building a package use `dotnet pack VoiceRing -c Release`. Verify compatible target net8.0-windows10.0.19041.0, x64 platform, win-x64 RuntimeIdentifier, and owvrcore.dll in published output. Preserve the host's higher compatible settings. MSIX requires the bluetooth device capability. For unpackaged apps verify Windows Bluetooth. For a framework-dependent WPF publish verify x64 .NET Desktop Runtime. For a self-contained release inspect the whole publish directory. Run the published executable, then verify session and BLE separately.
