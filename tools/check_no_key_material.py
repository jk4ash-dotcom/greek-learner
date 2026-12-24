#!/usr/bin/env python3
import re
import subprocess
import sys

KEY_MATERIAL = re.compile(
    r"(?:^|/)(?:[^/]+\.(?:jks|keystore|p12|pfx|password|pem|key|pk8|der|jceks)"
    r"|(?:keystore|key|signing)\.properties)$",
    re.IGNORECASE,
)


def main() -> int:
    repo = sys.argv[1] if len(sys.argv) > 1 else "."
    res = subprocess.run(
        ["git", "-C", repo, "ls-files", "-z"],
        capture_output=True,
        check=False,
    )
    if res.returncode != 0:
        err = res.stderr.decode("utf-8", "replace").strip() or "git ls-files failed"
        print(f"cannot check tracked files: {err}", file=sys.stderr)
        return 2
    tracked = [p for p in res.stdout.decode("utf-8", "surrogateescape").split("\0") if p]
    if not tracked:
        print("cannot check tracked files: git ls-files returned no files", file=sys.stderr)
        return 2
    bad = [p for p in tracked if KEY_MATERIAL.search(p)]
    if bad:
        print("tracked key material: " + ", ".join(bad), file=sys.stderr)
        return 1
    print(f"no key material tracked ({len(tracked)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
