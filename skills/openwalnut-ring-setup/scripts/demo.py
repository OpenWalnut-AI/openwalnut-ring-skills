"""Plan or build a reviewed OpenWalnut demo. Never install an app or touch a ring."""
import argparse
import hashlib
import json
import os
import platform
from pathlib import Path
import runpy
import subprocess
import sys

BASE=Path(__file__).resolve().parent.parent
COMMON=runpy.run_path(str(BASE/"scripts/ring.py"))
TARGETS=COMMON["TARGETS"]
REVISIONS=json.loads((BASE/"references/revisions.json").read_text("utf-8"))
APK="artifacts/OpenWalnutVoiceRing-"
PRODUCTS={
 "ios":".cache/ios/Build/Products/Release-iphoneos/OpenWalnutVoiceRing.app",
 "android":APK+"Android.apk", "flutter-android":APK+"Flutter.apk", "rn-android":APK+"RN.apk",
 "rn-ios":".cache/rn-ios/Build/Products/Release-iphoneos/HelloWorld.app",
 "flutter-ios":".cache/flutter-ios/Build/Products/Release-iphoneos/Runner.app",
 "flutter-macos":"artifacts/OpenWalnut-Voice-Ring-Flutter-macOS.zip",
 "flutter-windows":"demos/flutter/build/windows/x64/runner/Release/voice_ring_lab.exe",
 "macos":"artifacts/OpenWalnut Voice Ring Native.app",
 "windows":"DesktopDemo/bin/Release/net8.0-windows10.0.19041.0/win-x64/publish/OpenWalnutVoiceRingDemo.exe"}
GENERATED={"android":"demos/android/src/main/assets/lab.html","ios":"demos/ios/lab.html",
           "flutter":"demos/flutter/assets/lab.html","react-native":"demos/react-native/lab.js"}
def recipe(t):
    if t=="windows":
        return ".",[["dotnet","publish","DesktopDemo","-c","Release","-r","win-x64","--self-contained","true"]]
    if t=="flutter-windows":
        return "demos/flutter",[["flutter","pub","get"],["flutter","build","windows","--release","-t","lib/main.dart"]]
    if t=="macos":
        return ".",[["/bin/bash","./build-desktop.sh"]]
    return ".",[["/bin/bash","./scripts/build.sh",t]]

def fingerprint(f):
    b=f.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode("ascii")+b"\x00"+b).hexdigest()

def file_checks(root, sdk):
    issues={}
    for name,expected in REVISIONS[sdk]["files"].items():
        file=root/name
        try:
            if file.resolve()!=file:
                issues[name]="LINKED"
            elif not file.is_file():
                issues[name]="MISSING"
            elif file.stat().st_size>2000000 or fingerprint(file)!=expected:
                issues[name]="DIFFERS"
        except (OSError,RuntimeError):
            issues[name]="UNREADABLE"
    return issues

def plan(root,t,host):
    sdk,dest,demo,tools=TARGETS[t]
    working,commands=recipe(t)
    revision=REVISIONS[sdk]
    blocked=[]
    needed="Windows" if dest=="windows" else "Darwin"
    if host!=needed:
        blocked.append("REVIEW_ALTERNATE_ANDROID_HOST" if dest=="android" else "HOST_MISMATCH")
    issues=file_checks(root,sdk)
    if issues:
        blocked.append("CHECKOUT_OR_REVIEW_DIFFERENCES")
    result=dict(target=t,referenceCommit=revision["ref"],referenceHost=needed,
                workingDirectory=working,commands=commands,expectedProduct=PRODUCTS[t],
                fileDifferences=issues,blocked=blocked,deviceVerification=False)
    if sdk in GENERATED and dest!="windows":
        result["generatedFile"]=GENERATED[sdk]
        result["requirements"]=["bash","python3"]
    if dest=="ios":
        result["signing"]="unsigned, sign separately for device"
    if t=="rn-android":
        result["androidComponents"]=["platforms;android-36","build-tools;35.0.0","ndk;27.0.12077973"]
    if t.startswith("rn-"):
        result["demoNode"]="24"
    return result

def git_ok(root,ref):
    git=COMMON["resolve_exe"]("git",root)
    if not git:
        return False
    def check(*args):
        return subprocess.check_output([git,"--no-optional-locks","-c","core.fsmonitor=false","-c",
            "core.untrackedCache=false",*args],cwd=root,timeout=45,stderr=subprocess.DEVNULL).strip()
    return (Path(os.fsdecode(check("rev-parse","--show-toplevel"))).resolve()==root and
            check("rev-parse","HEAD")==ref.encode("ascii") and
            not check("status","--porcelain=v1","--untracked-files=normal"))

def build(root,result):
    if result["blocked"]:
        raise ValueError("Resolve plan blockers before building.")
    if not git_ok(root,result["referenceCommit"]):
        raise ValueError("Use a clean, pinned SDK checkout or review local changes manually. Never reset user work.")
    t=result["target"]
    details=COMMON["problems"](t,platform.system(),os.environ.get("PROCESSOR_ARCHITEW6432") or platform.machine(),
        platform.mac_ver()[0] if platform.system()=="Darwin" else platform.version(),{})
    if details:
        raise ValueError("Check OS and architecture before running.")
    if "generatedFile" in result:
        f=root/result["generatedFile"]
        if f.resolve()!=f or (f.exists() and f.is_dir()):
            raise ValueError("Unsafe generated destination.")
    for folder in (".cache","artifacts","reports"):
        if (root/folder).resolve()!=root/folder:
            raise ValueError("Review linked output directories first.")
    for cmd in result["commands"]:
        if cmd[0]!="/bin/bash":
            exe=COMMON["resolve_exe"](cmd[0],root)
            if not exe or Path(exe).suffix.lower() in (".cmd",".bat"):
                raise ValueError("Use reviewed native terminal commands for missing or batch-based tools.")
            cmd=[exe]+cmd[1:]
        subprocess.run(cmd,cwd=root/result["workingDirectory"],check=True,timeout=3600)
    product=root/result["expectedProduct"]
    if not product.exists():
        raise ValueError("Build returned zero. Expected product missing. Inspect actual output before continuing.")
    print("Build returned zero and expected path exists. Confirm freshness and signing. Installation and BLE still unverified.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target",choices=TARGETS)
    ap.add_argument("--root",required=True,type=Path,help="root of SDK checkout, not your host project")
    ap.add_argument("--build",action="store_true",help="execute reviewed local demo build, which may fetch dependencies and write outputs")
    args=ap.parse_args()
    try:
        root=args.root.resolve()
        if not root.is_dir() or root.parent==root:
            raise ValueError("Select an existing SDK directory.")
        result=plan(root,args.target,platform.system())
        print(json.dumps(result,indent=2),flush=True)
        if args.build:
            build(root,result)
        return 0
    except (OSError,ValueError,subprocess.SubprocessError) as ex:
        print(str(ex) if isinstance(ex,ValueError) else type(ex).__name__+" during build. Check first local error.",file=sys.stderr)
        return 2
if __name__=="__main__":
    sys.exit(main())
