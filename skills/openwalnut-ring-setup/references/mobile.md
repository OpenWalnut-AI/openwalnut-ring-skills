# Native mobile recipes

Use these native rules for standalone mobile SDKs and for RN's native adapters where indicated. Flutter uses the separate Flutter payload. The quoted commands assume the correct repository root, trusted sources and an authorized local development environment.

## iOS · ios

[Guide](https://docs.openwalnut.ai/docs/voice-ring/ios) · [Source](https://github.com/OpenWalnut-AI/openwalnut-voice-ring-ios)

1. Use macOS with full Xcode and an arm64 iPhone running iOS 15+. Verify `xcode-select -p`, `xcodebuild -version`, SDK, supported OS and `xcrun devicectl list devices`. Check developer mode, trust, cable, unlocked status and Xcode destination eligibility. Older Xcode may lack devicectl. Use Xcode Devices and Simulators or `xcrun xctrace list devices` then. Native iOS and RN iOS payloads are device-only. Do not reject an Intel Mac just because the phone target is arm64.
2. In the native demo repo verify `demos/ios/OpenWalnutVoiceRing.xcodeproj`, scheme OpenWalnutVoiceRing and `scripts/build.sh`. Review the script and env.sh. For an unsigned compile use `./scripts/build.sh ios`. If tooling in that revision blocks the wrapper, inspect the Xcode project and build the scheme directly. The wrapper itself needs Python 3 to render the demo. For the optional simulated suite also check Node 24 and Chrome before `./scripts/build.sh test`. Browser checks are simulated.
3. Prefer the existing working signing configuration. If new, open `open demos/ios/OpenWalnutVoiceRing.xcodeproj` and configure the app target. Enable automatic signing, select a confirmed team and available stable Bundle ID. Respect personal-only signing. Confirm the Personal Team label in Xcode's account UI. Never guess from a certificate name or an email. Do not change the app ID for quota failures. Never commit personal signing settings. Select the correct phone and run (⌘R) for interactive first-time setup.
4. When the team, app ID and device are already configured, automate authorized builds. Use `xcodebuild -project demos/ios/OpenWalnutVoiceRing.xcodeproj -scheme OpenWalnutVoiceRing -showdestinations`. Match one eligible physical device. Use the Xcode destination ID for xcodebuild and the corresponding CoreDevice identifier for devicectl. They may differ. Check build settings locally for team, signing, deployment target and bundle ID. If multiple SDKs or projects are installed, keep the same DEVELOPER_DIR for every command.
5. For this demo only, with shell variables assigned from validated local values, use a fresh private derived-data directory. Never run with placeholders. Do not add provisioning-update or device-registration flags without an approved need.
   
```sh
DD="$(mktemp -d)" || exit 1
xcodebuild -project demos/ios/OpenWalnutVoiceRing.xcodeproj -scheme OpenWalnutVoiceRing -configuration Debug -destination "platform=iOS,id=$DEST_ID" -derivedDataPath "$DD" build
```

Stop on failure. Find the single built application for the target using TARGET_BUILD_DIR and WRAPPER_NAME or the fresh Debug-iphoneos directory. Check bundle ID, signature, actual signing team and phone before install. Never replace an unrelated existing app. Run these individually, proceeding only after each succeeds.

```sh
codesign --verify --strict "$APP"
xcrun devicectl device install app --device "$CORE_ID" "$APP"
xcrun devicectl device process launch --device "$CORE_ID" "$BUNDLE_ID"
```

Confirm foreground UI and session readiness. If provisioning is missing, return to interactive first-run signing. If the OS requires developer trust, let the user inspect only their own developer entry. Keep the previous account and application ID across upgrades. Do not expose the private key or full signing identity.

### Existing iOS app

Identify app target and configuration. Add NSBluetoothAlwaysUsageDescription with an accurate user-facing purpose and include FullRing.swift with all matching device frameworks. Link FlutterPluginRegistrant and permission_handler_apple without embedding. Embed and sign the other dynamic frameworks including Flutter and App. Preserve inherited flags and add -ObjC. Resolve duplicate Protobuf/SwiftProtobuf with the app owner instead of removing unrelated packages. Inspect any existing Flutter engine conflict first. Use main-thread, long-lived FullRing, the opened callback, JSON event decoder and serialized calls. Release only after close completes. Validate both build and actual app startup, not just link success.

## Android · android

[Guide](https://docs.openwalnut.ai/docs/voice-ring/android) · [Source](https://github.com/OpenWalnut-AI/openwalnut-voice-ring-android)

1. Use AndroidX, Java 17, compileSdk 36, minSdk at least 24 (Android 7+), arm64-v8a, armeabi-v7a or x86_64. Check host Gradle JVM, SDK 36, matching build tools, SDK root, wrappers, USB debugging and `adb devices -l`. Match a physical phone. Check OS and ABI locally with `adb -s "$SERIAL" shell getprop ro.build.version.sdk` and `adb -s "$SERIAL" shell getprop ro.product.cpu.abilist`. ADB serials stay local.
2. Inspect demos/android for the README-selected build root, actual wrapper, application module and flavors. At the reviewed snapshot this is a root application project. Use ./scripts/build.sh android in the repository on macOS, or check ./gradlew assembleDebug in demos/android after rendering the UI. Do not use :app:assembleDebug here. For a standard wrapper project verify `./gradlew --version` and `./gradlew tasks --all` before running the existing app debug assembly task (for example `./gradlew :app:assembleDebug` only when an app subproject actually exists). On Windows use `.\gradlew.bat`. Respect locked wrapper and AGP versions. Never replace a missing wrapper with random global Gradle.
3. Verify the fresh APK's application ID, ABI, variant and signing. Install only to the selected device with `adb -s "$SERIAL" install "$APK"` for a fresh single APK. For existing installations verify owner, signing continuity and update intent before using -r. Handle splits with the project's verified install task or Android Studio. Launch the verified exported launcher using `adb -s "$SERIAL" shell am start -W -n "$COMPONENT"` or the IDE. Confirm the activity remains visible. Never remove apps or clear their data to resolve a signing mismatch.
4. For host integration copy the whole sdk/android/repo as the project's local Maven repo, avoiding directory collisions. Include google(), mavenCentral(), the local directory and https://storage.googleapis.com/download.flutter.io in dependencyResolutionManagement.repositories. Use the correct Groovy/Kotlin DSL. Add ai.walnut.owvr_runtime:flutter_release:1.0 in the app module. 1.0 identifies a local artifact, not the upstream revision. Keep R8 for release, inspect release linking and use matching FullRing.java at app/src/main/java/ai/walnut/owvr. A single AAR is insufficient.
5. Run one foreground ComponentActivity on the main thread. Forward permissions or pre-grant through the host UI. Android 12+ needs runtime BLUETOOTH_SCAN and BLUETOOTH_CONNECT. Older phones require fine location and location services. Reopen after Activity recreation. Keep media key handling optional, preserve the system fallback, and distinguish OS HID pairing from the app's normal BLE scan. Close on account change.
