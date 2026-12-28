"""Offline tests for the skill and its installer. Requires Python 3.9+ and Git."""
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/openwalnut-ring-setup"
INSTALLER = ROOT / "openwalnut-ring-setup-v0.2.0.py"
INVENTORY = SKILL / "scripts/ring.py"
DEMO = SKILL / "scripts/demo.py"
PROVISION = SKILL / "scripts/provision.py"
RESULT = SKILL / "scripts/result.py"
ring = runpy.run_path(str(INVENTORY))
demo = runpy.run_path(str(DEMO))
provision = runpy.run_path(str(PROVISION))
result = runpy.run_path(str(RESULT))
bundle = runpy.run_path(str(INSTALLER))


def cli(*args, data=None, status=0):
    out = subprocess.run(
        [sys.executable, "-I", *map(str, args)], cwd=ROOT, input=data, text=True,
        capture_output=True, timeout=30, env={**os.environ, "PYTHONUTF8": "1"}
    )
    if out.returncode != status:
        raise AssertionError((args, out.returncode, out.stderr))
    return out.stdout


class Packaging(unittest.TestCase):
    def test_reproducible(self):
        cli(ROOT / "tools/build_installer.py", "--check")
        for path, data in bundle["FILES"].items():
            self.assertEqual((SKILL / path).read_bytes(), data.encode())
        readme = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("name: " + SKILL.name, readme.split("---", 2)[1])
        for link in re.findall(r"\]\((references/[^)]+)\)", readme):
            self.assertTrue((SKILL / link).is_file(), link)

    def test_agents(self):
        for agent, base in [("codex", ".agents"), ("claude", ".claude"), ("opencode", ".opencode")]:
            with self.subTest(agent=agent), tempfile.TemporaryDirectory() as directory:
                project = Path(directory).resolve() / "项目 demo"
                project.mkdir()
                cmd = [INSTALLER, "--agent", agent, "--project", project]
                cli(*cmd)
                self.assertEqual(list(project.iterdir()), [])
                cli(*cmd, "--apply")
                here = project / base / "skills" / SKILL.name
                for name, data in bundle["FILES"].items():
                    self.assertEqual((here / name).read_bytes(), data.encode())
                self.assertIn("Already installed", cli(*cmd, "--apply"))
                entry = here / "SKILL.md"
                entry.write_bytes(b"local edits")
                cli(*cmd, "--apply", status=2)
                self.assertEqual(entry.read_bytes(), b"local edits")

    def test_export(self):
        with tempfile.TemporaryDirectory() as directory:
            cli(INSTALLER, "--export", directory, "--apply")
            self.assertTrue((Path(directory) / SKILL.name / "SKILL.md").is_file())

    def test_link_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            target = root / "elsewhere"
            target.mkdir()
            try:
                (root / ".agents").symlink_to(target, target_is_directory=True)
            except OSError:
                self.skipTest("symlink permission unavailable")
            cli(INSTALLER, "--agent", "codex", "--project", root, "--apply", status=2)
            self.assertEqual(list(target.iterdir()), [])


class Planning(unittest.TestCase):
    def test_routes(self):
        self.assertEqual(len(ring["TARGETS"]), 10)
        for key, (sdk, dest, _, _) in ring["TARGETS"].items():
            with self.subTest(target=key), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                report = json.loads(cli(INVENTORY, "inspect", "--target", key, "--root", tmp))
                self.assertEqual(report["target"], key)
                self.assertEqual(report["repository"], ring["ROOT"] + sdk)
                self.assertRegex(demo["REVISIONS"][sdk]["ref"], r"^[0-9a-f]{40}$")
                host = "Windows" if dest == "windows" else "Darwin"
                self.assertTrue(demo["plan"](root, key, host)["fileDifferences"])
                self.assertTrue(demo["plan"](root, key, "Linux")["blocked"])
                with patch.dict(demo["plan"].__globals__, {"file_checks": lambda *a: {}}):
                    planned = demo["plan"](root, key, host)
                    self.assertFalse(planned["blocked"])
                    self.assertTrue(planned["commands"])
                    self.assertFalse(planned["deviceVerification"])
                self.assertEqual(list(root.iterdir()), [])

    def test_host_constraints(self):
        cases = [
            ("ios", "Linux", "x86_64", "6", {}, "MAC_REQUIRED"),
            ("macos", "Darwin", "arm64", "11.0", {}, "MACOS_12_REQUIRED"),
            ("windows", "Windows", "ARM64", "10.0.26000", {}, "WINDOWS_X64_REQUIRED"),
            ("windows", "Windows", "AMD64", "10.0.18362", {}, "WINDOWS_19041_REQUIRED"),
            ("flutter-windows", "Windows", "AMD64", "10.0.19045", {"cmake":"3.20.1"}, "CMAKE_3_21_REQUIRED"),
            ("rn-android", "Linux", "x86_64", "6", {"java":"21.0.1"}, "CHECK_GRADLE_USES_JDK17")
        ]
        for *args, check in cases:
            with self.subTest(check=check):
                self.assertIn(check, ring["problems"](*args))

    def test_dependencies(self):
        def inventory(target, *extra):
            report = json.loads(cli(INVENTORY, "inspect", "--target", target, *extra))
            return report, report["seen"] + report["notFoundOnPath"]
        self.assertNotIn("dotnet", inventory("windows", "--mode", "prebuilt")[1])
        self.assertEqual(inventory("rn-ios")[0]["demoMinimumOS"], "15.1")
        self.assertIn("pod", inventory("rn-ios")[1])
        self.assertIn("python3", inventory("ios")[1])
        self.assertNotIn("python3", inventory("ios", "--mode", "host")[1])
        self.assertNotIn("node", inventory("ios")[1])
        self.assertIn("node", inventory("ios", "--suite")[1])
        self.assertIn("ndk;27.0.12077973", inventory("rn-android")[0]["requiredComponents"])

    def test_no_build_on_drift(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            file = root / "env.sh"
            file.write_bytes(b"test")
            self.assertEqual(demo["fingerprint"](file), hashlib.sha1(b"blob 4\0test").hexdigest())
            plan = demo["plan"](root, "ios", "Darwin")
            self.assertEqual(plan["fileDifferences"]["env.sh"], "DIFFERS")
            with patch("subprocess.run") as call, self.assertRaises(ValueError):
                demo["build"](root, plan)
            call.assert_not_called()

    def test_package_preview(self):
        self.assertIn("platforms;android-36", cli(PROVISION, "android", "android-platform"))
        self.assertIn("35.0.0", cli(PROVISION, "rn-android", "rn-build-tools"))
        self.assertIn("27.0.12077973", cli(PROVISION, "rn-android", "rn-ndk"))
        cli(PROVISION, "ios", "android-tools", status=2)
        cli(PROVISION, "android", "rn-ndk", status=2)

    def test_pinned_checkout(self):
        with tempfile.TemporaryDirectory() as td:
            origin = Path(td).resolve() / "fixture"
            dest = origin.parent / "clone"
            origin.mkdir()
            env = dict(GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_GLOBAL=os.devnull,
                       GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_COUNT="1",
                       GIT_CONFIG_KEY_0="url." + origin.as_uri() + ".insteadOf",
                       GIT_CONFIG_VALUE_0=ring["ROOT"] + "ios.git")
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=origin).decode().strip()
            with patch.dict(os.environ, env):
                git("init", "-q")
                (origin / "sample").write_bytes(b"source")
                git("add", "sample")
                git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
                ref = git("rev-parse", "HEAD")
                args = [PROVISION, "ios", "checkout", "--dest", dest, "--commit"]
                cli(*args, "main", status=2)
                cli(*args, ref)
                self.assertFalse(dest.exists())
                cli(*args, ref, "--apply")
                self.assertEqual((dest / "sample").read_bytes(), b"source")
                cli(*args, ref, "--apply", status=2)


class Diagnostics(unittest.TestCase):
    def test_nested_cause(self):
        for msg, code in [
            ("MIInstallerErrorDomain Code 13", "INSTALL_GENERIC"),
            ("MIInstallerErrorDomain Code 13 maximum number of installed apps using a free developer profile", "FREE_PROFILE_LIMIT"),
            ("device unauthorized", "ADB_AUTH"), ("Bluetooth denied", "BLE_DENIED"),
            ("Permission denied (publickey)", "ACCESS"), ("device offline", "DEVICE_UNAVAILABLE"),
            ("library not loaded", "IOS_LINK"), ("no space left", "DISK"), ("other", "UNKNOWN")
        ]:
            with self.subTest(code=code):
                reply = cli(INVENTORY, "diagnose", data=msg + " example@private.invalid")
                self.assertEqual(json.loads(reply)["code"], code)
                self.assertNotIn("private.invalid", reply)

    def test_device_redaction(self):
        raw = "List of devices attached\nsecret1 unauthorized\nsecret2 device\nemulator-42 device"
        with patch.dict(ring["devices"].__globals__, {"invoke": lambda args: raw}):
            counts = ring["devices"]("android", {"adb":"adb"})
            self.assertEqual(counts, dict(online=1, unauthorized=1, virtual=1, offline=0, other=0))

    def test_acceptance(self):
        def summary(mode, **checks):
            return result["reduce_result"](dict(target="ios", mode=mode, checks=checks))
        self.assertEqual(summary("demo", source="pass", build="pass", install="blocked")["firstUnmet"], "install")
        self.assertFalse(summary("offline", source="pass", build="pass", session="pass")["deviceVerified"])
        passed = {key:"pass" for key in result["MILESTONES"]}
        self.assertTrue(summary("integrate", **passed)["hostIntegrationVerified"])
        self.assertFalse(summary("demo", **passed)["hostIntegrationVerified"])
        passed["read"] = "no_data"
        self.assertFalse(summary("integrate", **passed)["deviceVerified"])
        with self.assertRaises(ValueError):
            summary("demo", audio_path="private")


if __name__ == "__main__":
    unittest.main()
