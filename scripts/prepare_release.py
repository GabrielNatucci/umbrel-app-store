"""Confere as imagens públicas e prepara os manifestos para revisão."""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

APP = Path(__file__).resolve().parents[1] / "gabriel-ownbrief"
SOURCE = "https://github.com/GabrielNatucci/Ownbrief"
PACKAGE = "gabrielnatucci/ownbrief"
VERSION = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
DIGEST = r"sha256:[0-9a-f]{64}"
ACCEPT = (
    "application/vnd.oci.image.index.v1+json, "
    "application/vnd.oci.image.manifest.v1+json, "
    "application/vnd.docker.distribution.manifest.list.v2+json, "
    "application/vnd.docker.distribution.manifest.v2+json"
)


def registry_json(url, headers=None, digest=None):
    request = Request(url, headers=headers or {})
    with urlopen(request, timeout=20) as response:
        content = response.read()
    if digest and f"sha256:{hashlib.sha256(content).hexdigest()}" != digest:
        raise ValueError("O conteúdo retornado pelo GHCR diverge do digest solicitado.")
    return json.loads(content)


def verify_image(reference, component, version, revision):
    repository = f"{PACKAGE}-{component}"
    match = re.fullmatch(rf"ghcr\.io/{repository}@({DIGEST})", reference)
    if not match:
        raise ValueError(f"Referência por digest inválida para {component}.")

    params = urlencode({"service": "ghcr.io", "scope": f"repository:{repository}:pull"})
    token = registry_json(f"https://ghcr.io/token?{params}")["token"]
    headers = {"Authorization": f"Bearer {token}", "Accept": ACCEPT}
    base = f"https://ghcr.io/v2/{repository}"
    digest = match[1]
    manifest = registry_json(f"{base}/manifests/{digest}", headers, digest)
    if "manifests" in manifest:
        amd64 = [
            entry["digest"]
            for entry in manifest["manifests"]
            if entry.get("platform", {}).get("os") == "linux"
            and entry.get("platform", {}).get("architecture") == "amd64"
        ]
        if len(amd64) != 1 or not re.fullmatch(DIGEST, amd64[0]):
            raise ValueError(
                f"{component} precisa de exatamente uma imagem linux/amd64."
            )
        digest = amd64[0]
        manifest = registry_json(f"{base}/manifests/{digest}", headers, digest)

    config_digest = manifest["config"]["digest"]
    if not re.fullmatch(DIGEST, config_digest):
        raise ValueError(f"Digest de configuração inválido para {component}.")
    config = registry_json(f"{base}/blobs/{config_digest}", headers, config_digest)
    if (config.get("os"), config.get("architecture")) != ("linux", "amd64"):
        raise ValueError(f"A configuração de {component} não é linux/amd64.")
    labels = config["config"]["Labels"]
    expected = {"source": SOURCE, "version": version, "revision": revision}
    if any(
        labels.get(f"org.opencontainers.image.{key}") != value
        for key, value in expected.items()
    ):
        raise ValueError(f"Origem, versão ou revisão OCI divergente em {component}.")
    print(f"{component}: manifesto público linux/amd64 e metadados OCI conferidos.")


def replace_line(text, pattern, replacement):
    result, count = re.subn(pattern, replacement, text, flags=re.MULTILINE)
    if count != 1:
        raise ValueError(f"Campo ausente ou duplicado no manifesto local: {pattern}")
    return result


def prepare_release(metadata, app=APP):
    version = metadata["version"]
    revision = metadata["revision"]
    if not re.fullmatch(VERSION, version) or not re.fullmatch(
        r"[0-9a-f]{40}", revision
    ):
        raise ValueError("A versão ou a revisão Git do artefato é inválida.")

    app_manifest = app / "umbrel-app.yml"
    compose = app / "docker-compose.yml"
    manifest_text = app_manifest.read_text(encoding="utf-8")
    compose_text = compose.read_text(encoding="utf-8")
    current = re.search(rf'^version: "({VERSION})"$', manifest_text, re.MULTILINE)
    if not current:
        raise ValueError("A versão atual do manifesto é inválida.")
    if "disabled: false\n" in manifest_text:
        previous = tuple(map(int, current[1].split(".")))
        if tuple(map(int, version.split("."))) <= previous:
            raise ValueError("A nova versão do Ownbrief deve ser maior que a atual.")

    for component in ("backend", "frontend"):
        image = metadata[component]
        verify_image(image, component, version, revision)
        compose_text = replace_line(
            compose_text,
            rf"^    image: .+ # ownbrief-release {component}$",
            f"    image: {image} # ownbrief-release {component}",
        )

    manifest_text = replace_line(
        manifest_text, r"^disabled: (true|false)$", "disabled: false"
    )
    manifest_text = replace_line(
        manifest_text, r"^version: .+$", f'version: "{version}"'
    )
    compose.write_text(compose_text, encoding="utf-8")
    app_manifest.write_text(manifest_text, encoding="utf-8")
    print(f"Versão {version} preparada localmente. Revise os dois arquivos juntos.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "metadata", type=Path, help="ownbrief-release.json do GitHub Actions"
    )
    args = parser.parse_args()
    try:
        prepare_release(json.loads(args.metadata.read_text(encoding="utf-8")))
    except HTTPError as error:
        sys.exit(
            f"GHCR retornou HTTP {error.code}. Confira a visibilidade pública e os digests."
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Não foi possível preparar a versão: {error}")


if __name__ == "__main__":
    main()
