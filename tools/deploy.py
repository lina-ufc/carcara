#!/usr/bin/env python3
"""Deploy Carcara to the Grasshopper UserObjects folder (dev convenience, Windows + macOS).

Mirrors the whole deployable folder  <repo>/release/  ->  <UserObjects>/carcara/
(crc_modules package + userobjects/*.ghuser + version.txt), exactly what the
GitHub installer copies for end users.

    conda run -n carcara python tools/deploy.py            # default UserObjects
    conda run -n carcara python tools/deploy.py --dest DIR # override target parent

UserObjects folder (same as Grasshopper.Folders.DefaultUserObjectFolder):
  Windows: %APPDATA%\\Grasshopper\\UserObjects
  macOS:   ~/Library/Application Support/McNeel/Rhinoceros/8.0/Plug-ins/
           Grasshopper (b45a29b1-4343-4035-989e-044e8580d9cf)/UserObjects
Restart Grasshopper (or Rhino) after deploying.
"""

import argparse
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "release")
GH_PLUGIN_GUID = "b45a29b1-4343-4035-989e-044e8580d9cf"


def default_userobjects():
    if sys.platform == "win32":
        return os.path.join(os.environ["APPDATA"], "Grasshopper", "UserObjects")
    if sys.platform == "darwin":
        return os.path.join(
            os.path.expanduser("~"), "Library", "Application Support", "McNeel",
            "Rhinoceros", "8.0", "Plug-ins", f"Grasshopper ({GH_PLUGIN_GUID})", "UserObjects")
    raise SystemExit(f"Unsupported platform {sys.platform!r}; pass --dest")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dest", help="UserObjects folder (default: Grasshopper's)")
    args = parser.parse_args()

    user_objects = args.dest or default_userobjects()
    dst = os.path.join(user_objects, "carcara")
    os.makedirs(user_objects, exist_ok=True)

    # Stale pre-restructure container.
    stale = os.path.join(user_objects, "carcara-modules")
    if os.path.isdir(stale):
        shutil.rmtree(stale)
        print("Removed stale carcara-modules/")

    # Mirror: wipe then copy (like robocopy /MIR), skipping caches.
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))

    print(f"Deployed to {dst}")
    print("Restart Grasshopper to load the components.")


if __name__ == "__main__":
    main()
