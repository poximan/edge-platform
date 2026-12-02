import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from src.catalog import ArtifactCatalog
from src.publication_policy import PublicationPolicy


class CatalogTest(unittest.TestCase):
    def test_each_read_reflects_publication_without_inspecting_general_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            policy = Mock(spec=PublicationPolicy)
            catalog = ArtifactCatalog(root, policy)
            self.assertEqual(catalog.groups(), [])

            group = root / "informe"
            group.mkdir()
            staging = group / ".informe.tmp"
            staging.write_bytes(b"document")
            self.assertEqual(catalog.groups(), [])
            self.assertIsNone(catalog.lookup("informe", staging.name))

            published = staging.rename(group / "Informe final.pdf")
            self.assertEqual(catalog.groups(), [("informe", ["Informe final.pdf"])])
            self.assertEqual(catalog.lookup("informe", published.name), published)
            policy.allows.assert_not_called()

            published.unlink()
            self.assertEqual(catalog.groups(), [])
            self.assertIsNone(catalog.lookup("informe", published.name))

    def test_apks_are_checked_and_symlinks_are_excluded(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            group = root / "apps"
            group.mkdir()
            apk = group / "version.APK"
            apk.write_bytes(b"package")
            (group / "descarga.pdf").symlink_to(apk)
            (root / "otro-grupo").symlink_to(group, target_is_directory=True)

            policy = Mock(spec=PublicationPolicy)
            policy.allows.return_value = False
            catalog = ArtifactCatalog(root, policy)
            self.assertEqual(catalog.groups(), [])
            policy.allows.assert_called_once_with(apk)
            self.assertIsNone(catalog.lookup("apps", "descarga.pdf"))
            self.assertIsNone(catalog.lookup("otro-grupo", apk.name))
            self.assertIsNone(catalog.lookup("apps", apk.name))

            policy.allows.return_value = True
            self.assertEqual(catalog.groups(), [("apps", [apk.name])])
            self.assertEqual(catalog.lookup("apps", apk.name), apk)
