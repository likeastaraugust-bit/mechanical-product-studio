"""Install pinned, project-local DWG tools on Apple Silicon, then reuse offline."""

import fcntl
import hashlib
import os
import platform
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ.get("ARM_DWG_CACHE", Path.cwd() / "work/dwgtool")).resolve()
SDK = CACHE / "dotnet-10.0.405"
DOTNET = SDK / "dotnet"
BRIDGE = CACHE / "build/bin/Bridge/release_net10.0/Bridge.dll"
READER = CACHE / "bin/dwgread"
DOWNLOADS = CACHE / "downloads"
LOG = CACHE / "build.log"


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def fetch(url, checksum):
    target = DOWNLOADS / url.split("/")[-1]
    algorithm = "sha512" if len(checksum) == 128 else "sha256"
    if not target.exists() or digest(target, algorithm) != checksum:
        with tempfile.TemporaryDirectory(dir=DOWNLOADS) as tmp:
            local = Path(tmp) / target.name
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "3",
                    "--connect-timeout",
                    "25",
                    "--proto",
                    "=https",
                    "-o",
                    local,
                    url,
                ],
                check=True,
            )
            if digest(local, algorithm) != checksum:
                raise ValueError(f"{target.name} failed {algorithm} verification")
            local.replace(target)
    return target


def build(folder, *command):
    with LOG.open("ab") as log:
        proc = subprocess.run(
            command, cwd=folder, stdout=log, stderr=subprocess.STDOUT, check=False
        )
    if proc.returncode:
        raise RuntimeError(f"{command[0]} failed in {folder.name}. See {LOG}")


def install_reader():
    archive = fetch(
        "https://ftp.gnu.org/gnu/libredwg/libredwg-0.15.tar.xz",
        "0be320387464f1ef272cd0fdfe89ef3cebe2f9e01de53371a98e4baf6e7784ac",
    )
    pkg = fetch(
        "https://distfiles.ariadne.space/pkgconf/pkgconf-2.3.0.tar.xz",
        "3a9080ac51d03615e7c1910a0a2a8df08424892b5f13b0628a204d3fcce0ea8b",
    )
    with tempfile.TemporaryDirectory(dir=CACHE) as temp:
        tmp = Path(temp)
        for source in [pkg, archive]:
            build(tmp, "tar", "-xf", source)
        conf = tmp / "pkgconf-2.3.0"
        common = ["--disable-shared", "--disable-dependency-tracking"]
        build(conf, "./configure", *common)
        build(conf, "make", "-j4")
        src = tmp / "libredwg-0.15"
        build(
            src,
            "./configure",
            *common,
            "PKG_CONFIG=../pkgconf-2.3.0/pkgconf",
            "CFLAGS=-O1 -g0",
            "--disable-bindings",
            "--disable-python",
            "--disable-write",
            "--disable-docs",
            "--disable-werror",
        )
        build(src, "make", "-j4", "-C", "src")
        build(src, "make", "-j4", "-C", "programs", "dwgread")
        READER.parent.mkdir(exist_ok=True)
        (src / "programs/dwgread").replace(READER)


def install_bridge():
    if not DOTNET.is_file():
        archive = fetch(
            "https://dotnetcli.blob.core.windows.net/dotnet/Sdk/10.0.405/"
            "dotnet-sdk-10.0.405-osx-arm64.tar.gz",
            "4930fde3d05c805ea811953d18fdad639dc5b06d865a24a5cbfa19552ec136b5"
            "cd30795d73c9cac5df4ec7e3f8c9236df154d2edb3ee3adbee0156f674cf4543",
        )
        with tempfile.TemporaryDirectory(dir=CACHE) as temp:
            directory = Path(temp) / SDK.name
            directory.mkdir()
            build(directory, "tar", "-xf", archive)
            directory.replace(SDK)
    cad = fetch(
        "https://codeload.github.com/DomCR/ACadSharp/tar.gz/66e5ca98e93ee7de7a68ef661d64d8acc01a16e7",
        "d59a553f2f293925a0c806ecf5006266f5121072e3ad9ec6905b93771ec64b47",
    )
    utilities = fetch(
        "https://codeload.github.com/DomCR/CSUtilities/tar.gz/19ed548e34623a07cc440bb1dae080cd94e6b076",
        "3b92475f6b8b4e70242b77eac49ca609299c33228e7c0c987b04f2676c5a8049",
    )
    with tempfile.TemporaryDirectory(dir=CACHE) as temp:
        temp_path = Path(temp)
        src = temp_path / "src"
        build(
            temp_path,
            "tar",
            "-xf",
            cad,
            "--strip-components",
            "1",
            f"ACadSharp-{cad.name}/src/ACadSharp",
        )
        cs = src / "CSUtilities"
        cs.mkdir()
        build(cs, "tar", "-xf", utilities, "--strip-components", "1")
        # 3.8.67 hardcodes DIMATFIT=3. Keep the actual table setting on both paths.
        dwg = src / "ACadSharp/IO/DWG"
        patch(
            dwg / "DwgStreamWriters/DwgObjectWriter.cs",
            "this._writer.WriteBitShort(3);",
            "this._writer.WriteBitShort((short)dimStyle.DimensionTextArrowFit);",
        )
        patch(
            dwg / "DwgStreamReaders/DwgObjectReader.cs",
            "dimStyle.DimensionFit = this._objectReader.ReadBitShort();",
            "dimStyle.DimensionTextArrowFit = (TextArrowFitType)this._objectReader.ReadBitShort();",
        )
        build(
            CACHE,
            DOTNET,
            "build",
            HERE / "Bridge.csproj",
            "--source",
            DOWNLOADS,
            "--artifacts-path",
            CACHE / "build",
            "--disable-build-servers",
            "-c",
            "Release",
            f"-p:CadSource={temp_path}",
            "-p:TargetFrameworks=net10.0",
            "-p:SignAssembly=false",
            "-p:GeneratePackageOnBuild=false",
            "-p:GenerateDocumentationFile=false",
            "-p:NuGetAudit=false",
        )


def patch(path, before, after):
    content = path.read_text()
    if content.count(before) != 1:
        raise ValueError(f"Unexpected ACadSharp source in {path.name}")
    path.write_text(content.replace(before, after))


def ensure_tools():
    if (platform.system(), platform.machine()) != ("Darwin", "arm64"):
        raise RuntimeError("This bootstrap targets macOS on Apple Silicon.")
    os.environ.update(
        DOTNET_ROOT=str(SDK),
        DOTNET_CLI_HOME=str(CACHE / "cli"),
        NUGET_PACKAGES=str(CACHE / "nuget"),
        DOTNET_CLI_TELEMETRY_OPTOUT="1",
        DOTNET_NOLOGO="1",
        DOTNET_GENERATE_ASPNET_CERTIFICATE="false",
        DOTNET_CLI_WORKLOAD_UPDATE_NOTIFY_DISABLE="1",
    )
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    with (CACHE / "build.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        stamp = CACHE / "source.sha256"
        key = "".join(digest(HERE / f) for f in ["Bridge.csproj", "Program.cs", "bootstrap.py"])
        targets = [
            DOTNET,
            BRIDGE,
            BRIDGE.with_name("ACadSharp.dll"),
            BRIDGE.with_suffix(".runtimeconfig.json"),
            BRIDGE.with_suffix(".deps.json"),
        ]
        if not all(t.is_file() for t in targets) or not stamp.exists() or stamp.read_text() != key:
            install_bridge()
            stamp.write_text(key)
        if not READER.is_file():
            install_reader()
