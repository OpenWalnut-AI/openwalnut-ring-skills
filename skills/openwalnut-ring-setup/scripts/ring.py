"""OpenWalnut Voice Ring 0.2.0 preview. Python 3.9+. Default inventory is local only."""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERSION = "0.2.0"
TARGETS = json.loads((Path(__file__).resolve().parent.parent / "references/targets.json").read_text("utf-8"))
ROOT = "https://github.com/OpenWalnut-AI/openwalnut-voice-ring-"
DOC = "https://docs.openwalnut.ai/docs/voice-ring/"
PMS = "brew winget apt-get dnf pacman zypper scoop choco mise asdf fvm fnm volta".split()
VERSION_ARGS = {
    "java": ["-version"], "xcodebuild": ["-version"], "adb": ["version"],
    "dotnet": ["--list-sdks"], "node": ["--version"], "git": ["--version"],
    "swift": ["--version"], "cmake": ["--version"]
}

def resolve_exe(name, root):
    folders = [p for p in os.get_exec_path() if os.path.isabs(p)]
    if name in ("adb", "sdkmanager"):
        for var in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
            sdk = os.environ.get(var)
            if sdk and os.path.isabs(sdk):
                folders += [str(Path(sdk) / "platform-tools"), str(Path(sdk) / "cmdline-tools/latest/bin")]
        default = {"Darwin": Path.home()/"Library/Android/sdk", "Linux": Path.home()/"Android/Sdk",
                   "Windows": Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Android/Sdk"}.get(platform.system())
        if default:
            folders += [str(default/"platform-tools"), str(default/"cmdline-tools/latest/bin")]
    if name == "vswhere" and os.environ.get("ProgramFiles(x86)"):
        folders += [str(Path(os.environ["ProgramFiles(x86)"])/"Microsoft Visual Studio/Installer")]
    for folder in folders:
        if not os.path.isabs(folder):
            continue
        file = shutil.which(str(Path(folder)/name), path=folder)
        if file:
            path = Path(file).resolve()
            if root == path or (root.parent!=root and root in path.parents and root!=Path.home()) or Path.cwd() == path.parent:
                continue
            return str(path)
    return None

def invoke(argv, timeout=15):
    try:
        result = subprocess.run(argv, cwd=tempfile.gettempdir(), stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout,
                                env={**os.environ, "GIT_TERMINAL_PROMPT":"0", "DOTNET_CLI_TELEMETRY_OPTOUT":"1",
                                     "DOTNET_NOLOGO":"1","LC_ALL":"C"})
        if result.returncode:
            return None
        return result.stdout.decode("utf-8", "replace")
    except (OSError, subprocess.TimeoutExpired):
        return None

def num(s):
    return tuple(int(x) for x in re.findall(r'\d+', s)[:3])

def problems(target, host, arch, os_release, versions):
    if not target:
        return []
    sdk, dest = TARGETS[target][:2]
    out = []
    if dest in ("ios", "macos"):
        if host != "Darwin":
            out.append("MAC_REQUIRED")
        elif dest=="macos" and os_release and num(os_release) < (12,):
            out.append("MACOS_12_REQUIRED")
        elif dest=="macos" and arch not in ("arm64","x86_64"):
            out.append("VERIFY_MAC_ARCH")
    if dest == "windows":
        if host != "Windows":
            out.append("WINDOWS_HOST_REQUIRED")
        else:
            if arch.lower() not in ("amd64","x86_64","x64"):
                out.append("WINDOWS_X64_REQUIRED")
            if os_release and num(os_release)<(10,0,19041):
                out.append("WINDOWS_19041_REQUIRED")
    if dest=="android" and host not in ("Windows","Darwin","Linux"):
        out.append("VERIFY_ANDROID_TOOLCHAIN_HOST")
    if dest=="android" and num(versions.get("java",""))[:1] not in [(),(17,)]:
        out.append("CHECK_GRADLE_USES_JDK17")
    if sdk=="macos" and "swift" in versions and num(versions["swift"])<(5,9):
        out.append("SWIFT_5_9_REQUIRED")
    if target=="flutter-windows" and "cmake" in versions and num(versions["cmake"])<(3,21):
        out.append("CMAKE_3_21_REQUIRED")
    if sdk=="windows" and "dotnet" in versions and not any(v.startswith("8.") for v in versions["dotnet"].split()):
        out.append("CHECK_DOTNET8_FOR_SOURCE")
    if "node" in versions and sdk=="ios" and not versions["node"].startswith("24."):
        out.append("NODE24_FOR_IOS_SUITE_ONLY")
    if sdk=="flutter" and "flutter" in versions and versions["flutter"]!="3.38.4":
        out.append("VERIFY_FLUTTER_COMPATIBILITY_WITH_3_38_4")
    if sdk=="flutter" and "dart" in versions and num(versions["dart"])<(3,10):
        out.append("CHECK_DART_3_10")
    return out

def inspect_project(root):
    signs = []
    for f, k in [("pubspec.yaml","flutter"),("settings.gradle","gradle"),("settings.gradle.kts","gradle"),
                 ("Package.swift","swiftpm"),("gradlew","gradle"),("gradlew.bat","gradle"),
                 ("android/settings.gradle","android-subproject"),("android/settings.gradle.kts","android-subproject")]:
        if (root/f).is_file():
            signs.append(k)
    if any(root.glob("*.csproj")) or any(root.glob("*.sln")):
        signs.append("dotnet")
    if any(root.glob("*.xcodeproj")) or any(root.glob("*.xcworkspace")):
        signs.append("xcode")
    pkg = root/"package.json"
    if pkg.is_file() and not pkg.is_symlink() and pkg.stat().st_size < 1500000:
        try:
            data=json.loads(pkg.read_text("utf-8"))
            if any("react-native" in data.get(group,{}) for group in ["dependencies","devDependencies","peerDependencies"]):
                signs.append("react-native")
        except (ValueError,TypeError,AttributeError):
            signs.append("package-json-unreadable")
    for f in ("yarn.lock","pnpm-lock.yaml","package-lock.json","bun.lock","Podfile","Gemfile","global.json",".fvmrc"):
        if (root/f).is_file():
            signs.append(f)
    for d in ("ios","android","react-native","flutter"):
        if (root/"demos"/d).is_dir():
            signs.append("demo-"+d)
    if (root/"DesktopDemo").is_dir() and (root/"VoiceRing").is_dir():
        signs.append("demo-windows")
    if (root/"build-desktop.sh").is_file() and (root/"Package.swift").is_file():
        signs.append("demo-macos")
    return sorted(set(signs))

def devices(dest, tools):
    if dest=="android" and tools.get("adb"):
        result=invoke([tools["adb"],"devices","-l"])
        if result is None:
            return {"query":"failed"}
        counts = dict(online=0, offline=0, unauthorized=0, other=0, virtual=0)
        for line in result.splitlines():
            fields=line.split()
            if len(fields)<2 or fields[0] in ("*","List","adb:"):
                continue
            state=fields[1]
            if state=="device":
                counts["virtual" if fields[0].startswith("emulator-") else "online"]+=1
            else:
                counts[state if state in ("offline","unauthorized") else "other"]+=1
        return counts
    if dest=="ios" and tools.get("xcrun"):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"list.json"
            ok=invoke([tools["xcrun"],"devicectl","list","devices","--json-output",str(path)],25)
            if ok is not None:
                try:
                    items=json.loads(path.read_text("utf-8"))["result"]["devices"]
                    phones=[x for x in items if str(x.get("hardwareProperties",{}).get("deviceType","")).lower()=="iphone"]
                    return {"records":len(items),"iPhoneRecords":len(phones),
                            "pairedRecords":sum(x.get("connectionProperties",{}).get("pairingState")=="paired" for x in phones),
                            "eligibility":"check Xcode destinations, paired does not prove available"}
                except (KeyError,OSError,TypeError,AttributeError,ValueError):
                    pass
        return {"query":"unknown-check-xcode"}
    return {"query":"manual-or-tool-missing"}

def local_sdk(root, sdk, demo):
    files={"ios":["demos/ios/OpenWalnutVoiceRing.xcodeproj","scripts/build.sh","sdk"],
           "android":["demos/android","sdk/android/repo"],
           "flutter":["demos/flutter/pubspec.yaml","sdk/flutter/pubspec.yaml"],
           "react-native":["demos/react-native"],
           "macos":["Package.swift","build-desktop.sh"],
           "windows":["DesktopDemo","VoiceRing/VoiceRing.csproj"]}
    return {rel:(root/rel).exists() for rel in ["README.md"]+files[sdk]}

def inspect(args):
    root=Path(args.root).resolve()
    if not root.is_dir():
        raise ValueError("ROOT_NOT_FOUND")
    host=platform.system()
    release=platform.mac_ver()[0] if host=="Darwin" else platform.version() if host=="Windows" else platform.release()
    arch=platform.machine()
    if host=="Windows":
        arch=os.environ.get("PROCESSOR_ARCHITEW6432") or os.environ.get("PROCESSOR_ARCHITECTURE") or arch
    t=args.target
    names=["git"]
    if t:
        sdk,dest,demo,tools=TARGETS[t]
        names.extend(tools.split())
        if args.suite and sdk in ("ios","android","react-native","flutter"):
            names+=["node","python3"]
        if args.mode=="demo" and sdk in ("ios","android","react-native","flutter") and dest!="windows":
            names+=["python3","bash"]
        if args.mode=="demo" and t=="rn-ios":
            names+=["pod"]
        if args.mode=="prebuilt":
            if t!="windows":
                raise ValueError("Prebuilt is for Windows native only")
            names=[]
        names=list(dict.fromkeys(names))
    paths={k:resolve_exe(k,root) for k in names}
    versions={}
    failed=[]
    if args.probe:
        for key,path in paths.items():
            if path and key in VERSION_ARGS:
                output=invoke([path]+VERSION_ARGS[key])
                values=re.findall(r'(?<![\d.])\d+\.\d+(?:\.\d+)?',output or "")
                if values:
                    versions[key]=" ".join(values[:10] if key=="dotnet" else values[:1])
                else:
                    failed.append(key)
    if args.extended:
        for key,opts in {"flutter":["--version","--machine"],"dart":["--version"],"npm":["--version"],"pod":["--version"]}.items():
            path=paths.get(key)
            if not path:
                continue
            if Path(path).suffix.lower() in (".cmd",".bat"):
                failed.append(key)
                continue
            output=invoke([path]+opts,30) or ""
            if key=="flutter":
                try:
                    output=json.loads(output).get("frameworkVersion","")
                except (ValueError, AttributeError):
                    output=""
            version=re.search(r"(?<![\d.])\d+\.\d+(?:\.\d+)?", output if isinstance(output,str) else "")
            if version:
                versions[key]=version.group()
            else:
                failed.append(key)
    out=dict(schema=1, version=VERSION,host=host,osVersion=".".join(map(str,num(release))),arch=arch,
             remoteHints=[k for k in ("CI","SSH_CONNECTION","CODESPACES","WSL_DISTRO_NAME","REMOTE_CONTAINERS") if os.getenv(k)],
             containerHint=Path("/.dockerenv").exists(),freeGiB=round(shutil.disk_usage(root).free/2**30,1),
             writableHint=os.access(root,os.W_OK),project=inspect_project(root),
             managers=[k for k in PMS if resolve_exe(k,root)],target=t,
             seen=[k for k,v in paths.items() if v],notFoundOnPath=[k for k,v in paths.items() if not v],
             versions=versions,unknownProbes=failed,checks=problems(t,host,arch,release,versions),
             next="SELECT_TARGET" if not t else "CHECK_SOURCE_AND_REQUIREMENTS")
    out["mode"]=args.mode
    if t and args.mode=="demo":
        if sdk=="react-native" and "node" in versions and not versions["node"].startswith("24."):
            out["checks"].append("CHECK_NODE24_FOR_RN_DEMO")
        if sdk=="flutter" and "dart" in versions and not ( (3,10,3)<=num(versions["dart"])<(4,) ):
            out["checks"].append("FLUTTER_DEMO_DART_3_10_3_TO_BELOW_4")
        if dest=="android" and host!="Darwin":
            out["checks"].append("VERIFY_NATIVE_ANDROID_BUILD_ON_THIS_HOST")
        if t=="rn-android":
            out["requiredComponents"]=["platforms;android-36","build-tools;35.0.0","ndk;27.0.12077973"]
        if t=="rn-ios":
            out["demoMinimumOS"]="15.1"
        if sdk in ("android","react-native","flutter") and dest=="android" and not os.environ.get("ANDROID_HOME"):
            out["checks"].append("VERIFY_ANDROID_HOME_OR_SDK_PATH")
    if not t:
        out["targets"]=list(TARGETS)
    else:
        out.update(repository=ROOT+sdk,guide=DOC+sdk,demo=demo,layoutHints=local_sdk(root,sdk,demo))
        if args.devices:
            out["devices"]=devices(dest,paths) if not (dest=="ios" and host!="Darwin") else {"query":"wrong-host"}
        if any(v.endswith("_REQUIRED") for v in out["checks"]):
            out["next"]="RESOLVE_HOST_OR_TOOLCHAIN"
        if sdk=="flutter" and dest in ("windows","macos","android"):
            out["extraGuide"]=DOC+"flutter-desktop"
        if args.suite and sdk in ("ios","android","react-native","flutter"):
            out["manualSuiteCheck"]="Python 3, Node 24, Google Chrome. Verify GUI install separately."
        if t=="windows":
            out["alternative"]="Self-contained demo requires no .NET SDK. This does not verify host integration."
    return out

RULES=[
 ("FREE_PROFILE_LIMIT",r"maximum number of installed apps using a free developer profile|达到.{0,15}免费.{0,12}上限","Keep Personal Team. Ask user to choose one unused free-profile app to remove. Explain data loss. Retry install only."),
 ("IOS_PROFILE",r"no profiles for|requires a development team|failed to register bundle identifier|provisioning profile .*doesn.t","Verify team, signing and unique ID. Do not rotate an existing app ID silently."),
 ("XCODE_MISSING",r"requires xcode|invalid active developer path|developer directory .*commandlinetools","Check selected Xcode and local DEVELOPER_DIR."),
 ("ADB_AUTH",r"device unauthorized|\bunauthorized\b.*usb|^\S+\s+unauthorized\s*$","Unlock target, verify USB debugging and accept this computer on the device."),
 ("DEVICE_UNAVAILABLE",r"device (?:is )?unavailable|unavailable.*iphone|device offline|no devices/emulators found","Check cable, trust, developer mode, target eligibility and toolchain compatibility."),
 ("ACCESS",r"repository not found|permission denied \(publickey\)|authentication failed|http.*\b(401|403)\b","Check approved repo access, SSO and transport. Never paste secrets."),
 ("NETWORK",r"could not resolve host|timed out connecting|certificate verify failed|unable to get local issuer","Check DNS, approved proxy, corporate CA or offline cache. Keep TLS verification enabled."),
 ("IOS_LINK",r"duplicate symbol|framework not found|library not loaded|building for .*simulator","Check device slices, matching payload, Protobuf duplication, embed/sign rules."),
 ("ANDROID_JAVA",r"requires java 17|unsupported class file major version|invalid source release","Compare Gradle JVM with required JDK 17 and wrapper."),
 ("DISK",r"no space left|disk full","Review destination and caches. Do not auto-delete files."),
 ("BLE_DENIED",r"bluetooth.*(denied|unauthorized)|bluetooth_scan.*permission","Review app and OS Bluetooth permissions. Retry from foreground after user action."),
 ("INSTALL_GENERIC",r"MIInstallerErrorDomain|ApplicationVerificationFailed|无法验证其完整性","Read nested recovery suggestion. Code 13 alone cannot identify the cause.")
]
def diagnose(data):
    for code,pattern,action in RULES:
        if re.search(pattern,data,re.I|re.M):
            return dict(code=code,next=action)
    return dict(code="UNKNOWN",next="Inspect first actionable nested cause locally. Share only sanitized text.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("inspect")
    p.add_argument("--root",default=".")
    p.add_argument("--target",choices=TARGETS)
    p.add_argument("--mode",choices=["demo","host","prebuilt"],default="demo",help="use host for integrating into your own project")
    p.add_argument("--suite",action="store_true",help="include optional mobile repository suite")
    p.add_argument("--probe",action="store_true",help="run trusted tool version probes, may initialize caches")
    p.add_argument("--extended",action="store_true",help="also run Flutter, Dart, npm and Pod version commands, may use caches or network")
    p.add_argument("--devices",action="store_true",help="query ADB or devicectl, may start local service")
    sub.add_parser("diagnose",help="read an error excerpt on stdin, emit only diagnosis")
    args=ap.parse_args()
    try:
        result=inspect(args) if args.cmd=="inspect" else diagnose(sys.stdin.read(512000))
    except (OSError,ValueError) as e:
        print(json.dumps({"error":"CHECK_PATH_OR_ACCESS","class":type(e).__name__}))
        return 2
    print(json.dumps(result,indent=2,ensure_ascii=True))
    return 0
if __name__=="__main__":
    sys.exit(main())
