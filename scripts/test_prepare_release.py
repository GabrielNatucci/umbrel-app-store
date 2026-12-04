import json
import re
import shutil
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import prepare_release as release

METADATA = {
    "version": "0.1.1",
    "revision": "c" * 40,
    "backend": f"ghcr.io/{release.PACKAGE}-backend@sha256:{'a' * 64}",
    "frontend": f"ghcr.io/{release.PACKAGE}-frontend@sha256:{'b' * 64}",
}


class PrepareReleaseTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.enterContext(patch("builtins.print"))
        self.app = Path(directory.name) / "app"
        self.app.mkdir()
        self.manifest = self.app / "umbrel-app.yml"
        self.compose = self.app / "docker-compose.yml"
        manifest = (release.APP / self.manifest.name).read_text(encoding="utf-8")
        self.manifest.write_text(
            re.sub(r'^version: .+$', 'version: "0.1.0"', manifest, flags=re.MULTILINE),
            encoding="utf-8",
        )
        shutil.copyfile(release.APP / self.compose.name, self.compose)

    def test_pins_both_digests_then_enables_app(self):
        manifest = self.manifest.read_text(encoding="utf-8").replace(
            "disabled: false\n", "disabled: true\n"
        )
        self.manifest.write_text(manifest, encoding="utf-8")
        compose = self.compose.read_text(encoding="utf-8")
        with patch.object(release, "verify_image") as verify:
            release.prepare_release(METADATA, self.app)
        self.assertEqual(verify.call_count, 2)
        self.assertEqual(release.APP.name, "gabriel-ownbrief")
        self.assertIn("id: gabriel-ownbrief\n", manifest)
        self.assertEqual(
            self.manifest.read_text(encoding="utf-8"),
            manifest.replace("disabled: true\n", "disabled: false\n").replace(
                'version: "0.1.0"\n', 'version: "0.1.1"\n'
            ),
        )
        updated_compose = self.compose.read_text(encoding="utf-8")
        self.assertIn("APP_HOST: gabriel-ownbrief_web_1\n", updated_compose)
        for component in ("backend", "frontend"):
            self.assertIn(METADATA[component], updated_compose)
        self.assertEqual(
            [
                line
                for line in updated_compose.splitlines()
                if " # ownbrief-release " not in line
            ],
            [line for line in compose.splitlines() if " # ownbrief-release " not in line],
        )

    def test_one_failed_image_leaves_both_files_unchanged(self):
        original = self.compose.read_bytes(), self.manifest.read_bytes()
        with (
            patch.object(
                release,
                "verify_image",
                side_effect=[None, ValueError("imagem inválida")],
            ),
            self.assertRaisesRegex(ValueError, "imagem inválida"),
        ):
            release.prepare_release(METADATA, self.app)
        self.assertEqual(
            original, (self.compose.read_bytes(), self.manifest.read_bytes())
        )

    def test_rejects_a_version_already_enabled(self):
        metadata = {**METADATA, "version": "0.1.0"}
        with (
            patch.object(release, "verify_image") as verify,
            self.assertRaisesRegex(ValueError, "maior que a atual"),
        ):
            release.prepare_release(metadata, self.app)
        verify.assert_not_called()

    def test_registry_rejects_unexpected_bytes(self):
        with (
            patch.object(
                release, "urlopen", return_value=BytesIO(json.dumps({}).encode())
            ),
            self.assertRaisesRegex(ValueError, "diverge do digest"),
        ):
            release.registry_json("https://ghcr.io", digest=f"sha256:{'0' * 64}")

    def test_checks_architecture_and_oci_labels_from_an_index(self):
        version, revision = METADATA["version"], METADATA["revision"]
        labels = {
            "org.opencontainers.image.source": release.SOURCE,
            "org.opencontainers.image.version": version,
            "org.opencontainers.image.revision": revision,
        }
        child = f"sha256:{'d' * 64}"
        config = f"sha256:{'e' * 64}"
        responses = [
            {"token": "read-only"},
            {
                "manifests": [
                    {
                        "platform": {"os": "linux", "architecture": "amd64"},
                        "digest": child,
                    }
                ]
            },
            {"config": {"digest": config}},
            {"os": "linux", "architecture": "amd64", "config": {"Labels": labels}},
        ]
        with patch.object(release, "registry_json", side_effect=responses) as registry:
            release.verify_image(METADATA["backend"], "backend", version, revision)
        self.assertEqual(registry.call_args_list[2].args[2], child)
        self.assertEqual(registry.call_args_list[3].args[2], config)
