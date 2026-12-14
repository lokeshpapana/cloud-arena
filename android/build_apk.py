#!/usr/bin/env python3
import os
import sys
import shutil
import subprocess
import zipfile
from pathlib import Path

def main():
    print("=" * 70)
    print(" 🛠️  CLOUDARENA ANDROID APK BUILDER 🛠️")
    print("=" * 70)

    # 1. Locate Tools
    jdk_bin = Path("C:/Program Files/Android/Android Studio/jbr/bin")
    javac = jdk_bin / "javac.exe"
    keytool = jdk_bin / "keytool.exe"

    # Ensure Android Studio JBR (Java 21) is used by d8.bat and apksigner.bat
    os.environ["JAVA_HOME"] = str(jdk_bin.parent)
    os.environ["PATH"] = str(jdk_bin) + os.pathsep + os.environ["PATH"]

    sdk_root = Path("C:/Users/lokes/AppData/Local/Android/Sdk")
    android_jar = sdk_root / "platforms/android-36.1/android.jar"
    
    build_tools = sdk_root / "build-tools/36.0.0"
    aapt2 = build_tools / "aapt2.exe"
    d8 = build_tools / "d8.bat"
    zipalign = build_tools / "zipalign.exe"
    apksigner = build_tools / "apksigner.bat"

    # Verify all tools exist
    for name, path in [
        ("javac", javac),
        ("keytool", keytool),
        ("android.jar", android_jar),
        ("aapt2", aapt2),
        ("d8", d8),
        ("zipalign", zipalign),
        ("apksigner", apksigner)
    ]:
        if not path.exists():
            print(f"[ERROR] Required tool not found: {name} at {path}")
            sys.exit(1)
        print(f"  [FOUND] {name}: {path.name}")

    project_dir = Path(__file__).resolve().parent
    build_dir = project_dir / "build"
    manifest_xml = project_dir / "AndroidManifest.xml"
    res_dir = project_dir / "res"
    src_dir = project_dir / "src"

    # Clean and create build dirs
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True)
    (build_dir / "gen").mkdir()
    (build_dir / "classes").mkdir()
    (build_dir / "dex").mkdir()

    print("\n[Step 1] Compiling Android resources with aapt2...")
    compiled_res = build_dir / "resources.zip"
    cmd1 = [str(aapt2), "compile", "--dir", str(res_dir), "-o", str(compiled_res)]
    res = subprocess.run(cmd1, capture_output=True, text=True)
    if res.returncode != 0:
        print("[FAIL] aapt2 compile error:\n", res.stderr)
        sys.exit(1)
    print("  Resource compilation succeeded.")

    print("\n[Step 2] Linking resources and generating R.java...")
    unaligned_res_apk = build_dir / "unaligned_res.apk"
    cmd2 = [
        str(aapt2), "link",
        "-I", str(android_jar),
        str(compiled_res),
        "--manifest", str(manifest_xml),
        "--java", str(build_dir / "gen"),
        "-o", str(unaligned_res_apk)
    ]
    res = subprocess.run(cmd2, capture_output=True, text=True)
    if res.returncode != 0:
        print("[FAIL] aapt2 link error:\n", res.stderr)
        sys.exit(1)
    print("  Resource linking succeeded. R.java generated.")

    print("\n[Step 3] Compiling Java source files with javac...")
    java_files = list(src_dir.rglob("*.java")) + list((build_dir / "gen").rglob("*.java"))
    java_file_paths = [str(f) for f in java_files]

    cmd3 = [
        str(javac),
        "-encoding", "UTF-8",
        "-source", "11",
        "-target", "11",
        "-cp", str(android_jar),
        "-d", str(build_dir / "classes")
    ] + java_file_paths
    res = subprocess.run(cmd3, capture_output=True, text=True)
    if res.returncode != 0:
        print("[FAIL] javac compilation error:\n", res.stderr)
        sys.exit(1)
    print(f"  Compiled {len(java_files)} Java source files into bytecode.")

    print("\n[Step 4] Converting bytecode to Dalvik Executable (classes.dex) with d8...")
    class_files = [str(f) for f in (build_dir / "classes").rglob("*.class")]
    cmd4 = [
        "cmd.exe", "/c", str(d8),
        "--lib", str(android_jar),
        "--min-api", "24",
        "--output", str(build_dir / "dex")
    ] + class_files
    res = subprocess.run(cmd4, capture_output=True, text=True)
    if res.returncode != 0:
        print("[FAIL] d8 conversion error:\n", res.stderr)
        sys.exit(1)
    dex_file = build_dir / "dex/classes.dex"
    if not dex_file.exists():
        print("[FAIL] classes.dex was not generated.")
        sys.exit(1)
    print(f"  classes.dex created ({dex_file.stat().st_size} bytes).")

    print("\n[Step 5] Injecting classes.dex into APK package...")
    unaligned_apk = build_dir / "unaligned.apk"
    shutil.copy2(unaligned_res_apk, unaligned_apk)
    with zipfile.ZipFile(unaligned_apk, 'a', compression=zipfile.ZIP_DEFLATED) as z:
        z.write(dex_file, arcname="classes.dex")
    print("  Injected classes.dex into unaligned APK.")

    print("\n[Step 6] 4-byte ZipAligning APK...")
    aligned_apk = build_dir / "aligned.apk"
    cmd6 = [str(zipalign), "-f", "4", str(unaligned_apk), str(aligned_apk)]
    res = subprocess.run(cmd6, capture_output=True, text=True)
    if res.returncode != 0:
        print("[FAIL] zipalign error:\n", res.stderr)
        sys.exit(1)
    print("  ZipAlign alignment succeeded.")

    print("\n[Step 7] Generating debug keystore...")
    keystore = build_dir / "debug.keystore"
    if not keystore.exists():
        cmd7 = [
            str(keytool), "-genkeypair", "-v",
            "-keystore", str(keystore),
            "-storepass", "android",
            "-alias", "androiddebugkey",
            "-keypass", "android",
            "-keyalg", "RSA",
            "-keysize", "2048",
            "-validity", "10000",
            "-dname", "CN=CloudArena, O=LocalDevice, C=US"
        ]
        res = subprocess.run(cmd7, capture_output=True, text=True)
        if res.returncode != 0:
            print("[FAIL] keytool error:\n", res.stderr)
            sys.exit(1)
        print("  Created debug signing keystore.")

    print("\n[Step 8] Signing APK with apksigner...")
    final_apk = project_dir / "CloudArena-v1.0.0-debug.apk"
    cmd8 = [
        "cmd.exe", "/c", str(apksigner), "sign",
        "--ks", str(keystore),
        "--ks-pass", "pass:android",
        "--ks-key-alias", "androiddebugkey",
        "--key-pass", "pass:android",
        "--out", str(final_apk),
        str(aligned_apk)
    ]
    res = subprocess.run(cmd8, capture_output=True, text=True)
    if res.returncode != 0:
        print("[FAIL] apksigner error:\n", res.stderr)
        sys.exit(1)

    print("\n[Step 9] Verifying APK signature...")
    cmd9 = ["cmd.exe", "/c", str(apksigner), "verify", "--verbose", str(final_apk)]
    res = subprocess.run(cmd9, capture_output=True, text=True)
    if res.returncode != 0:
        print("[FAIL] apksigner verify error:\n", res.stderr)
        sys.exit(1)

    apk_size = final_apk.stat().st_size
    print("\n" + "=" * 70)
    print(" 🚀 SUCCESS: NATIVE ANDROID APK SUCCESSFULLY BUILT & VERIFIED!")
    print(f" File Output : {final_apk}")
    print(f" File Size   : {apk_size:,} bytes ({apk_size / (1024*1024):.2f} MB)")
    print(f" Version     : v1.0.0 (versionCode 1)")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
