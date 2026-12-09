import unittest
from pathlib import Path, PurePosixPath

import yaml


STORE = Path(__file__).resolve().parents[1]
APP = STORE / "gabriel-hermes-webui"


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class HermesWebUIPackageTest(unittest.TestCase):
    def setUp(self):
        self.manifest = read_yaml(APP / "umbrel-app.yml")
        self.compose = read_yaml(APP / "docker-compose.yml")
        self.web = self.compose["services"]["web"]

    def test_store_registration(self):
        store_id = read_yaml(STORE / "umbrel-app-store.yml")["id"]
        self.assertEqual(self.manifest["id"], APP.name)
        self.assertTrue(APP.name.startswith(f"{store_id}-"))
        self.assertEqual(self.manifest["dependencies"], [])
        self.assertEqual(self.manifest["storage"]["dataRoot"], "data")
        for other in STORE.glob("*/umbrel-app.yml"):
            if other.parent != APP:
                self.assertNotEqual(self.manifest["port"], read_yaml(other)["port"])

    def test_authenticated_gateway_is_the_only_ingress(self):
        services = self.compose["services"]
        self.assertEqual(set(services), {"app_proxy", "web"})
        self.assertEqual(
            services["app_proxy"],
            {
                "environment": {
                    "APP_HOST": f"{APP.name}_web_1",
                    "APP_PORT": "8787",
                    "PROXY_AUTH_ADD": "true",
                },
            },
        )
        self.assertEqual(self.web["networks"], ["hermes"])
        self.assertEqual(self.compose["networks"], {"hermes": {}})
        for field in ("ports", "network_mode", "privileged", "volumes_from"):
            self.assertNotIn(field, self.web)

    def test_image_and_persistent_paths(self):
        self.assertEqual(self.web["platform"], "linux/amd64")
        self.assertRegex(
            self.web["image"], r"^ghcr\.io/nesquena/hermes-webui@sha256:[0-9a-f]{64}$"
        )
        environment = self.web["environment"]
        home = PurePosixPath(environment["HERMES_HOME"])
        self.assertEqual(environment["HERMES_WRITE_SAFE_ROOT"], str(home))
        for name in ("HERMES_WEBUI_STATE_DIR", "HERMES_WEBUI_DEFAULT_WORKSPACE"):
            self.assertEqual(PurePosixPath(environment[name]).parent, home)
        self.assertEqual(self.web["volumes"], [f"${{APP_DATA_DIR}}/data/hermes:{home}"])
        self.assertTrue((APP / "data/hermes").is_dir())


if __name__ == "__main__":
    unittest.main()
