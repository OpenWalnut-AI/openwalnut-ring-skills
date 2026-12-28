"""Preview one restricted action. Execute only after source review and authorization."""
import argparse
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import runpy

shared=runpy.run_path(str(Path(__file__).resolve().with_name("ring.py")))
TARGETS=shared["TARGETS"]
# No shell, no automatic elevation, no automatic license acceptance.
RECIPES={
    "git-brew":("Darwin","*",["brew","install","git"]),
    "jdk17-brew":("Darwin","android",["brew","install","openjdk@17"]),
    "pods-brew":("Darwin","ios macos",["brew","install","cocoapods"]),
    "git-winget":("Windows","*",["winget","install","--exact","--id","Git.Git","--source","winget"]),
    "net8-winget":("Windows","windows",["winget","install","--exact","--id","Microsoft.DotNet.SDK.8","--source","winget","--architecture","x64"]),
    "git-apt":("Linux","*",["apt-get","install","git"]),
    "jdk17-apt":("Linux","android",["apt-get","install","openjdk-17-jdk"]),
    "git-dnf":("Linux","*",["dnf","install","git"]),
    "jdk17-dnf":("Linux","android",["dnf","install","java-17-openjdk-devel"]),
    "rn-build-tools":("*","android",["sdkmanager","build-tools;35.0.0"]),
    "rn-ndk":("*","android",["sdkmanager","ndk;27.0.12077973"]),
    "android-platform":("*","android",["sdkmanager","platforms;android-36"]),
    "android-tools":("*","android",["sdkmanager","platform-tools"])
}
def action(target, op, system, rev, dest):
    sdk,osname=TARGETS[target][:2]
    if op=="checkout":
        if not rev or not re.fullmatch(r"[0-9a-f]{40}",rev):
            raise ValueError("NEED_VERIFIED_FULL_COMMIT")
        if not dest or not dest.is_absolute() or not dest.parent.is_dir() or os.path.lexists(dest):
            raise ValueError("NEED_NEW_ABSOLUTE_DESTINATION")
        return ["git", "clone","--no-checkout","--", shared["ROOT"]+sdk+".git", str(dest)]
    if op.startswith("rn-") and target!="rn-android":
        raise ValueError("WRONG_HOST_OR_TARGET")
    h,d,cmd=RECIPES[op]
    if (h not in ("*",system) or d!="*" and osname not in d.split()
        or op=="net8-winget" and sdk!="windows" or op=="pods-brew" and sdk!="flutter"):
        raise ValueError("WRONG_HOST_OR_TARGET")
    if d!="*" and shared["problems"](target,system,platform.machine(),platform.version() if system=="Windows" else "",{}):
        raise ValueError("VERIFY_HOST_FIRST")
    return list(cmd)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("target",choices=TARGETS)
    ap.add_argument("action",choices=["checkout"]+list(RECIPES))
    ap.add_argument("--commit")
    ap.add_argument("--dest",type=Path)
    ap.add_argument("--apply",action="store_true")
    a=ap.parse_args()
    try:
        argv=action(a.target,a.action,platform.system(),a.commit,a.dest)
        if not a.apply:
            print(json.dumps(dict(mode="preview",args=argv,checkoutDetached=a.commit if a.action=="checkout" else None)))
            return 0
        exe=shared["resolve_exe"](argv[0],Path.cwd().resolve())
        if not exe or Path(exe).suffix.lower() in (".cmd",".bat"):
            raise ValueError("INSPECT_TOOL_AND_USE_NATIVE_TERMINAL")
        argv[0]=exe
        def invoke(cmd,cwd):
            # Show native prompts to the operator but never redirect credentials to an agent.
            subprocess.run(cmd,cwd=cwd,check=True,timeout=1800,env={**os.environ,"GIT_TERMINAL_PROMPT":"0","HOMEBREW_NO_AUTO_UPDATE":"1"})
        if a.action=="checkout":
            a.dest.mkdir(mode=0o700,exist_ok=False)
            with tempfile.TemporaryDirectory() as empty:
                flags=["-c","core.hooksPath="+empty]
                invoke([exe]+flags+argv[1:],a.dest.parent)
                invoke([exe]+flags+["checkout","--detach",a.commit],a.dest)
                actual=subprocess.check_output([exe,"rev-parse","HEAD"],cwd=a.dest,timeout=10).decode().strip()
                if actual!=a.commit:
                    raise ValueError("REVISION_MISMATCH")
                print("Checked out",actual)
        else:
            with tempfile.TemporaryDirectory() as work:
                invoke(argv,work)
        print("Command completed. Recheck tool versions, payload and target before continuing.")
        return 0
    except ValueError as e:
        print(e,file=sys.stderr)
        return 2
    except (OSError,subprocess.SubprocessError) as e:
        print("Action incomplete:",type(e).__name__,"Inspect partial state before retry. No automatic cleanup.",file=sys.stderr)
        return 3
if __name__=="__main__":
    sys.exit(main())
