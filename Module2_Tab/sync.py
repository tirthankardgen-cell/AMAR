"""Verify or atomically deploy the public Module 2 source tree over authenticated SSH."""

import argparse
from getpass import getpass
import hashlib
from pathlib import Path, PurePosixPath
import posixpath
import re
import shlex
import stat
import uuid

import paramiko

BASE = Path(__file__).resolve().parent
RELEASES = "/home/pi/.local/share/immortals-tab-releases"
TARGET = "/home/pi/Desktop/Immortals_Tab"


def sources():
    files = {}
    for file in sorted(BASE.rglob("*")):
        rel = file.relative_to(BASE)
        if (
            "__pycache__" in rel.parts
            or any(p.startswith(".") for p in rel.parts)
            or not file.is_file()
        ):
            continue
        if (
            file.suffix in (".py", ".md", ".sh", ".xml", ".desktop")
            or rel.parts[0] in {"fonts", "icons", "locales"}
            and file.suffix in (".ttf", ".txt", ".svg", ".png", ".json")
            or rel.as_posix() == "kiosk/autostart"
        ):
            files[rel.as_posix()] = file.read_bytes()
    return files


def connect(note=None):
    if note:
        data = (
            Path(note)
            .read_text(encoding="utf-8-sig")
            .split("## Module 2 -", 1)[1]
            .split("\n## ", 1)[0]
        )
        password = re.search(r"(?m)^- Password: \x60([^\x60]+)\x60", data)[1]
    else:
        password = getpass("Module 2 SSH password: ")
    client = paramiko.SSHClient()
    client.load_system_host_keys(str(Path.home() / ".ssh/known_hosts"))
    client.connect(
        "module2.local",
        username="pi",
        password=password,
        timeout=10,
        banner_timeout=10,
        auth_timeout=10,
        look_for_keys=False,
        allow_agent=False,
    )
    return client


def shell(client, cmd):
    _, out, err = client.exec_command(cmd, timeout=30)
    data = out.read().decode()
    detail = err.read().decode()
    if out.channel.recv_exit_status():
        raise RuntimeError(detail or "Remote command failed")
    return data.strip()


def verify(sftp, path, files):
    found = set()

    def visit(directory):
        for entry in sftp.listdir_attr(directory):
            name = posixpath.join(directory, entry.filename)
            if stat.S_ISDIR(entry.st_mode):
                if entry.filename != "__pycache__":
                    visit(name)
            else:
                found.add(name[len(path) + 1 :])

    visit(path)
    if found != set(files):
        raise ValueError("Source file list differs on the Pi.")
    for name, data in files.items():
        with sftp.open(path + "/" + name, "rb") as f:
            if hashlib.sha256(f.read()).digest() != hashlib.sha256(data).digest():
                raise ValueError("Source differs: " + name)


def synchronize(client, push=False):
    files = sources()
    ident = hashlib.sha256(
        b"".join(
            k.encode() + b"\0" + hashlib.sha256(v).digest() for k, v in files.items()
        )
    ).hexdigest()[:20]
    release = RELEASES + "/" + ident
    with client.open_sftp() as sftp:
        if push:
            shell(client, "mkdir -p -m 700 " + RELEASES)
            try:
                sftp.stat(release)
            except FileNotFoundError:
                work = release + "-" + uuid.uuid4().hex
                sftp.mkdir(work, 0o700)
                for parent in sorted(
                    {str(PurePosixPath(k).parent) for k in files} - {"."}
                ):
                    shell(client, "mkdir -p -- " + shlex.quote(work + "/" + parent))
                for name, data in files.items():
                    remote = work + "/" + name
                    with sftp.open(remote, "wb") as f:
                        f.write(data)
                    sftp.chmod(
                        remote,
                        0o755
                        if name.endswith(".sh") or name == "kiosk/autostart"
                        else 0o644,
                    )
                verify(sftp, work, files)
                sftp.rename(work, release)
            verify(sftp, release, files)
            if shell(
                client,
                "if test -e "
                + TARGET
                + " && ! test -L "
                + TARGET
                + "; then echo unmanaged; fi",
            ):
                raise ValueError(
                    "Existing application directory requires a backup before switching releases."
                )
            tmp = TARGET + "-" + uuid.uuid4().hex
            sftp.symlink(release, tmp)
            sftp.posix_rename(tmp, TARGET)
        verify(sftp, TARGET, files)
    print(f"{len(files)} source files match {TARGET}; release {ident}")
    return ident


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--push", action="store_true")
    parser.add_argument("--access-note", type=Path)
    args = parser.parse_args()
    client = connect(args.access_note)
    try:
        synchronize(client, args.push)
    finally:
        client.close()
