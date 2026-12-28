# Reviewed demo build routes · 2026-12-28

Use for a fresh SDK demonstration. For integration in an existing product use its own build, dependencies, lifecycle and signing. The commands below apply to the revisions listed here. A newer release may change these details. Respect a user's pinned release or working checkout. Never reset to these commits without authorization. Verify a different checkout against its own docs and local manifests before execution.

| Repository | Reviewed main commit |
|---|---|
| iOS | 60eaf8a073b01f6cb5dff51a461fba2956b6e823 |
| Android | df1a149206bfcc6169cde653bd2680e185f92f46 |
| Flutter | 8f37ff181f011b055ab96ed20cdcb543413a233f |
| React Native | 30611f0c0378d45068a88bb484090ee04e142bb3 |
| macOS | 3f6733ab1e597e0a91bd6330c0a8932e3112ea88 |
| Windows | adcfa0ae0bc6da3f5a2fd98327179717cbd4c075 |
| Docs | fd36506cdf885f3296fdf02e3f0f3f942908417e |

## Shared demo preparation

- The iOS, Android, React Native and Flutter repositories document their Bash wrappers for macOS. Run only the requested target from the SDK root. Check Bash, python3, write access and cache space. Each wrapper sources env.sh and invokes Python to render the demonstration UI before building. Even an unsigned build via those wrappers needs Python 3. This does not impose Python on every host SDK integration. Never source this env.sh into the user's persistent shell. It sets local caches, creates directories and sets RCT_NEW_ARCH_ENABLED=0 for that build.
- Inspect scripts/render.py plus the four shared UI inputs index.html, suite.js, language.js, app.js under shared/. It rewrites demos/ios/lab.html, demos/android/src/main/assets/lab.html, demos/react-native/lab.js or demos/flutter/assets/lab.html according to the repository. Preserve edits in those paths. Use an isolated checkout if there are existing changes. If bypassing the wrapper check for fresh generated assets and render them only if required. The separate Flutter Windows desktop workflow does not run this wrapper.
- The test target needs Node 24, Python 3 and Google Chrome. Check the browser path or CHROME override. The RN test step may run npm ci then Jest. The Flutter suite also uses flutter test. To run only the shared behavioral checks use Node 24 in the SDK root with `node --test tests/suite.test.js`. These checks simulate the ring. Do not mark them as device evidence.
- Avoid the all target during onboarding. Gradle caches and Flutter package caches may need separate user-writable locations. Validate SDK sources, executable resolution, working tree and package hooks before building. Prefer an isolated trusted checkout with no preexisting caches, ignored build outputs or symlink redirects. The comparison checks selected files against Git blob IDs. It cannot authenticate the source or inspect every binary. A difference may be an intentional signing edit or CRLF checkout. Review it without erasing changes.
- On Linux or Windows use an Android project-native path only after inspecting the checkout. Do not assume every Bash wrapper works cross-platform. Check generated UI, Android SDK paths and Java before proceeding. Use gradlew.bat on Windows if provided. If the wrapper, generated resources or required tools are missing, give the exact dependency and use a supported builder. Keep this path labeled unverified until it runs.

## Commands, artifacts and signing

| Target | Command at repository root unless specified | Verify before proceeding |
|---|---|---|
| ios | `./scripts/build.sh ios` | Unsigned Release under .cache/ios. Use demos/ios/OpenWalnutVoiceRing.xcodeproj, scheme OpenWalnutVoiceRing, for the signed phone build. |
| android | `./scripts/build.sh android` | ANDROID_HOME and JDK 17. Single app at demos/android. The wrapper invokes `./gradlew assembleDebug` there, then copies build/outputs/apk/debug/owvr-debug.apk to artifacts/OpenWalnutVoiceRing-Android.apk. The Android Gradle Plugin is 8.13.2 and Gradle is 8.14. No app subproject here. |
| rn-android | `./scripts/build.sh rn-android` | Android SDK 36, Build Tools 35.0.0, NDK 27.0.12077973, Gradle 8.14. Uses `:app:assembleDebug` under demos/react-native/android. Verify artifacts/OpenWalnutVoiceRing-RN.apk. Its bundled JS allows this APK to run without Metro. |
| rn-ios | `./scripts/build.sh rn-ios` | CocoaPods. Unsigned Release under .cache/rn-ios. Sign via demos/react-native/ios/HelloWorld.xcworkspace, scheme HelloWorld. This demo specifies iOS 15.1, stricter than the base SDK. Debug may require Metro. |
| flutter-android | `./scripts/build.sh flutter-android` | Resolve packages, analyze, then build the Android app. Check artifacts/OpenWalnutVoiceRing-Flutter.apk and the AGP 8 compatibility block. |
| flutter-ios | `./scripts/build.sh flutter-ios` | Unsigned .cache/flutter-ios. Sign the Runner scheme in demos/flutter/ios/Runner.xcworkspace. Optional `./scripts/build.sh flutter-sim` is a separate Apple Silicon simulator build only. |
| flutter-macos | `./scripts/build.sh flutter-macos` | Check artifacts/OpenWalnut-Voice-Ring-Flutter-macOS.zip and the built voice_ring_lab.app. Use a full application bundle. |
| flutter-windows | In demos/flutter run `flutter pub get`, then `flutter build windows --release -t lib/main.dart` | Official CI builds lib/smoke.dart first and runs the EXE for an offline check. Always rebuild main.dart for the interactive app. Keep build/windows/x64/runner/Release/ intact including voice_ring_lab.exe. |
| macos | `./build-desktop.sh` | Verify ad hoc signed artifacts/OpenWalnut Voice Ring Native.app, including QuickJS-LICENSE. CLI uses a separate ./build.sh. |
| windows | `dotnet run --project DesktopDemo` or use the verified self-contained Windows artifact | For a fresh self-contained source publish use `dotnet publish DesktopDemo -c Release -r win-x64 --self-contained true`. Keep license and entire publish directory. CLI test is separate. |

## Version-specific checks

- RN demo uses Node 24 and npm, React Native 0.76.9, React 18.3.1, package-lock and a local file dependency on the 0.2.0 tarball. The manifest's engines floor of 18 does not replace the README's reference environment. The wrapper installs locked packages if the module is absent and runs tsc. Check stale node_modules separately. npm ci replaces existing modules. Use a fresh demo or preserve local work. The Android demo enables Hermes and disables the new architecture. Do not apply these choices indiscriminately to a user's app.
- Flutter local plugin is 0.2.1, with more permissive constraints than the demo. The demo pubspec and lock require Dart >=3.10.3 and <4.0.0. Its reference Flutter is 3.38.4. Never install a separate arbitrary Dart into Flutter.
- Native Windows package OpenWalnut.VoiceRing is 0.3.0 at this revision. Different SDK version numbers are normal. Do not mix packages to force numeric similarity across platforms.
- For the same Windows native revision only, [CI run 51690152125](https://github.com/OpenWalnut-AI/openwalnut-voice-ring-windows/actions/runs/51690152125) succeeded and listed the outer artifact OpenWalnut-Voice-Ring-Windows at review time. Its archive SHA-256 is 3c9b0b5ecaeab83aea8795765e516aa92bf49325e6730f5fad2fe25bdfa61357. Verify this digest only for the original outer Actions archive, before extraction. Never apply that digest to the inner native ZIP or a new run. Artifacts can expire or be removed. Confirm availability, permission, name and current provenance before use.
