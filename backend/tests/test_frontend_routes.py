import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

from app import main


class FrontendRouteTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.frontend_directory = Path(self.temporary_directory.name) / "dist"
        self.frontend_directory.mkdir()
        self.frontend_index = self.frontend_directory / "index.html"
        self.frontend_index.write_text("<html><div id=\"root\"></div></html>", encoding="utf-8")
        self.frontend_patch = patch.multiple(
            main,
            FRONTEND_DIR=self.frontend_directory,
            FRONTEND_INDEX=self.frontend_index,
        )
        self.frontend_patch.start()

    def tearDown(self):
        self.frontend_patch.stop()
        self.temporary_directory.cleanup()

    def test_client_route_serves_app_shell(self):
        response = asyncio.run(main.serve_frontend("dashboard"))

        self.assertEqual(Path(response.path), self.frontend_index)

    def test_existing_static_file_is_served(self):
        asset = self.frontend_directory / "assets" / "app.js"
        asset.parent.mkdir()
        asset.write_text("console.log('app')", encoding="utf-8")

        response = asyncio.run(main.serve_frontend("assets/app.js"))

        self.assertEqual(Path(response.path), asset)

    def test_unknown_api_route_does_not_fall_back_to_app_shell(self):
        with self.assertRaises(HTTPException) as error:
            asyncio.run(main.serve_frontend("api/not-found"))

        self.assertEqual(error.exception.status_code, 404)

    def test_path_outside_frontend_directory_is_rejected(self):
        with self.assertRaises(HTTPException) as error:
            asyncio.run(main.serve_frontend("../outside.txt"))

        self.assertEqual(error.exception.status_code, 404)
