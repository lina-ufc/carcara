# Dev Environment Setup (Windows + macOS)

Verified shell and toolchain setup for developing Carcara. Both OSes are first-class dev
machines, and the plugin must keep working in Rhino 8 on both. Everything here runs from the
repository root.

## What each workflow needs

| Workflow | Needs |
|---|---|
| Edit `crc_modules` + run tests | conda env `carcara` (Python 3.11+, `psycopg2-binary`, `shapely`, `pytest`, `python-dotenv`) |
| Build `.ghuser` (`tools/build_userobjects.py`, `make_release.py`) | the above + `pythonnet>=3.0` + Rhino 8 installed (for `GH_IO.dll`) + **macOS only:** a .NET runtime |
| Deploy to Grasshopper (`tools/deploy.py`) | conda env only |

One-time env creation (either OS):

```bash
conda create -n carcara python=3.11
conda run -n carcara pip install -r requirements.txt
```

## Always invoke through `conda run`

`conda run -n carcara python …` works in every shell, activated or not. Prefer it everywhere
(agents, fresh terminals, CI).

| Pattern | Example |
|---|---|
| **Preferred** | `conda run -n carcara python -m pytest tests/ -v` |
| Activate once, then bare `python` | `conda activate carcara`, then `python -m pytest tests/ -v` |

### Windows (PowerShell) specifics

- Bare `python` resolves to the Windows Store stub ("Python was not found") unless the env is
  activated. The interpreter is at `C:\ProgramData\anaconda3\envs\carcara\python.exe`
  (call it with `& "<path>" …`).
- In Windows PowerShell 5.1, never chain commands with `&&` (parse error). Use `;` or separate calls.
- The build uses .NET Framework (netfx), which ships with Windows. No extra install is needed.

### macOS (zsh) specifics

- `&&` chaining is fine.
- conda lives at `~/anaconda3`. The env is at `~/anaconda3/envs/carcara`.
- **.NET runtime for the build:** `brew install dotnet`. pythonnet defaults to *mono* on
  non-Windows, and mono isn't installed. `build_userobjects.py` therefore calls
  `pythonnet.load("coreclr")` on non-Windows. It finds the runtime via `DOTNET_ROOT`, then
  `/opt/homebrew/opt/dotnet/libexec`, then `/usr/local/share/dotnet`. Verified with dotnet 11
  and pythonnet 3.2.1. Rhino's bundled `Resources/dotnet/arm64` can't host pythonnet (no usable
  hostfxr), so don't point `DOTNET_ROOT` there.
- **GH_IO.dll** (found automatically):
  `/Applications/Rhino 8.app/Contents/Frameworks/RhCore.framework/Versions/A/Resources/ManagedPlugIns/GrasshopperPlugin.rhp/GH_IO.dll`.
  Do **not** use `Resources/ref/net48/GH_IO.dll`, which is a reference-only assembly.
- That GH_IO is a net48 image referencing Eto, System.Windows.Forms and System.Drawing. Under
  coreclr its types fail to load ("No module named 'GH_IO'") unless Rhino's own
  `System.Drawing.Common.dll`, `Eto.dll`, `System.Windows.Forms(.Primitives).dll` are
  `clr.AddReference`d first. `build_userobjects.py` does this (`MAC_GHIO_DEPS`).
- **No System.Drawing in the build:** Rhino's mac System.Drawing is a CoreGraphics port that
  crashes outside a running Rhino (`ObjCRuntime` / `Monitor.Enter` null). So the builders no
  longer call `Bitmap.FromStream`. They store the icon PNG as a byte array and re-type the item
  to drawing-bitmap with `vendor/componentizer/icon_patch.py`. This is the same code path on
  both OSes.

## Grasshopper UserObjects folder (deploy target)

Same as `Grasshopper.Folders.DefaultUserObjectFolder`, which the component `code.py` uses at runtime:

- Windows: `%APPDATA%\Grasshopper\UserObjects\carcara\`
- macOS: `~/Library/Application Support/McNeel/Rhinoceros/8.0/Plug-ins/Grasshopper (b45a29b1-4343-4035-989e-044e8580d9cf)/UserObjects/carcara/`
  (note the plug-in GUID in the folder name)

## Verification

In a fresh shell, each of these should succeed:

```bash
conda run -n carcara python --version
conda run -n carcara python -m pytest tests/ -q            # 434 passed, 1 skipped (2026-12)
conda run -n carcara python tools/build_userobjects.py     # 32 built, 0 failed
conda run -n carcara python tools/deploy.py                # mirrors release/ into UserObjects
```

Rebuilding rewrites every committed `.ghuser`, even without source changes, because the
componentizer calls `Guid.NewGuid()` per parameter. Commit rebuilt `.ghuser` files only when a
component actually changed, or revert the rest with `git checkout release/userobjects`.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Failed to create a default .NET runtime, which would have been "mono"` | `import clr` before the runtime was selected (mac) | Use `tools/build_userobjects.py` (it loads coreclr first), or `pythonnet.load("coreclr")` yourself |
| `ERROR: no .NET runtime found` | No dotnet installed (mac) | `brew install dotnet`, or set `DOTNET_ROOT` |
| `No module named 'GH_IO'` | GH_IO's Eto/WinForms deps not loaded, or the `ref/net48` copy was used | Use the `ManagedPlugIns/GrasshopperPlugin.rhp` copy. Check `MAC_GHIO_DEPS` still exist after a Rhino update |
| `No module named 'System.Drawing'` / ObjCRuntime crash | A builder still uses `System.Drawing.Bitmap` | Use `icon_patch.bitmap_icon_blob` (see above) |
| `pip install psycopg2` fails (`pg_config` not found) | source build of psycopg2 | Use `psycopg2-binary` (as in `requirements.txt`) |

## Driving a running Rhino from the shell (`rhinocode`)

Rhino 8 ships a CLI that runs a Python script **inside the open Rhino** (Rhino's CPython 3.9, full
RhinoCommon + Grasshopper SDK). Agents use it to smoke-test components and to edit
Grasshopper definitions programmatically.

- macOS: `/Applications/Rhino 8.app/Contents/Resources/bin/rhinocode`
- Windows: `C:\Program Files\Rhino 8\System\rhinocode.exe` (path not yet verified)

```bash
rhinocode list                         # running Rhino instances (Rhino must be open)
rhinocode command "_Grasshopper"       # run a Rhino command (here: open Grasshopper)
rhinocode script /abs/path/script.py   # run a script inside Rhino (absolute path)
```

Gotchas (verified 2026-12, Rhino 8.33, macOS):
- The script's `print` output is **not** returned to the shell. Write results to a file
  (`sys.stdout = open("/abs/out.txt", "w")`) and read that file afterwards.
- Start scripts with `#! python3` so they run in CPython, not IronPython.
- Open Grasshopper (`rhinocode command "_Grasshopper"`) before touching `Grasshopper.Instances`.
  `ActiveCanvas` can still be `None` for a few seconds after that.
- Smoke test that the deployed Carcara loads: count `Grasshopper.Instances.ComponentServer.ObjectProxies`
  with `Desc.Category == "Carcara"`. Expect 32, each with an icon.
