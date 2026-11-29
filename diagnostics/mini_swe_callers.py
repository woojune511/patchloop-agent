"""Package verified public dependencies and expose their Linux console scripts."""

import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

from patchloop.prepared_probe_dependencies import PreparedDependencies

DEPENDENCIES = "/tmp/patchloop-public-dependencies"
COMMANDS = "/tmp/patchloop-public-commands"
USER_BASE = "/tmp/patchloop-public-python"


def archive_dependencies(dependencies: PreparedDependencies, root: Path) -> Path:
    archive = root / "public-dependencies.tar"
    with TemporaryDirectory(dir=root) as temporary:
        snapshot = Path(temporary) / "site-packages"
        dependencies.verify(target=snapshot)
        with tarfile.open(archive, "x") as bundle:
            bundle.add(
                snapshot, arcname=Path(DEPENDENCIES).name,
                filter=lambda member: member.replace(
                    mtime=0, uid=0, gid=0, uname="", gname="", deep=False,
                ),
            )
    return archive


def setup_script(python: str, callers: list[tuple[str, str, str]]) -> str:
    """Provide prepared packages even when the public test wrapper sets PYTHONPATH."""
    return f"""set -e
python - <<'PY'
from importlib import metadata
from pathlib import Path
import re
import site
import sys

if f"{{sys.version_info.major}}.{{sys.version_info.minor}}" != {python!r}:
    raise RuntimeError("Prepared public dependencies target Python " + {python!r})
if not site.ENABLE_USER_SITE:
    raise RuntimeError("Public dependency site is disabled in the task image")

site_dir = Path(site.getusersitepackages())
site_dir.mkdir(parents=True, exist_ok=True)
(site_dir / "patchloop-public.pth").write_text({DEPENDENCIES!r} + "\\n", encoding="utf-8")
commands = Path({COMMANDS!r})
commands.mkdir()
for name, version, _ in {callers!r}:
    (distribution,) = metadata.Distribution.discover(name=name, path=[{DEPENDENCIES!r}])
    if distribution.version != version:
        raise RuntimeError(f"Expected prepared public caller {{name}}=={{version}}")
    for entry in distribution.entry_points:
        if entry.group != "console_scripts":
            continue
        if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", entry.name) is None:
            raise RuntimeError(f"Invalid public caller command {{entry.name}}")
        executable = commands / entry.name
        program = (f"#!{{sys.executable}}\\nfrom importlib.metadata import EntryPoint\\n"
                   f"raise SystemExit(EntryPoint({{entry.name!r}}, {{entry.value!r}},"
                   " 'console_scripts').load()())\\n")
        with executable.open("x", encoding="utf-8") as stream:
            stream.write(program)
        executable.chmod(0o755)
PY
python - <<'PY'
from importlib import import_module, metadata
from pathlib import Path

for name, version, source_root in {callers!r}:
    if metadata.version(name) != version:
        raise RuntimeError(f"Public caller {{name}} does not resolve to {{version}}")
    module = import_module(source_root.replace("/", "."))
    origins = [module.__file__] if getattr(module, "__file__", None) else list(module.__path__)
    if not origins or any(not Path(p).resolve().is_relative_to({DEPENDENCIES!r}) for p in origins):
        raise RuntimeError(f"Public caller {{name}} was not imported from the prepared files")
PY
"""
