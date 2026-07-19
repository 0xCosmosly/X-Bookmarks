import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch


MODULE_PATH = Path(__file__).parents[1] / "scripts" / "fetch_bookmarks_xquik.py"
SPEC = importlib.util.spec_from_file_location("fetch_bookmarks_xquik", MODULE_PATH)
assert SPEC and SPEC.loader
xquik = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(xquik)


class NormalizeBookmarkTests(unittest.TestCase):
    def test_normalizes_xquik_media_url(self):
        bookmark = xquik.normalize_bookmark(
            {
                "id": "1",
                "text": "Photo",
                "media": [
                    {
                        "mediaUrl": "https://images.example/photo.jpg",
                        "type": "photo",
                        "url": "https://t.co/link",
                    }
                ],
            }
        )

        self.assertEqual(
            bookmark["media"],
            [{"type": "photo", "url": "https://images.example/photo.jpg"}],
        )


class PaginationTests(unittest.TestCase):
    def test_since_id_stops_at_saved_bookmark_not_numeric_order(self):
        pages = [
            {
                "tweets": [
                    {"id": "100", "text": "newer tweet saved first"},
                    {"id": "5", "text": "older tweet saved later"},
                    {"id": "90", "text": "last processed bookmark"},
                    {"id": "80", "text": "already processed"},
                ]
            }
        ]

        with patch.object(xquik, "request_bookmarks_page", side_effect=pages):
            bookmarks = xquik.fetch_bookmarks(
                api_key="xq_test",
                base_url="https://example.test",
                count=20,
                all_pages=False,
                since_id="90",
                folder_id=None,
            )

        self.assertEqual([item["id"] for item in bookmarks], ["100", "5"])

    def test_since_id_continues_until_marker_page(self):
        pages = [
            {
                "tweets": [{"id": "3", "text": "first"}],
                "next_cursor": "cursor-2",
            },
            {"tweets": [{"id": "2", "text": "second"}, {"id": "1", "text": "seen"}]},
        ]

        with patch.object(xquik, "request_bookmarks_page", side_effect=pages) as request:
            bookmarks = xquik.fetch_bookmarks(
                api_key="xq_test",
                base_url="https://example.test",
                count=20,
                all_pages=False,
                since_id="1",
                folder_id=None,
            )

        self.assertEqual([item["id"] for item in bookmarks], ["3", "2"])
        self.assertEqual(request.call_count, 2)


if __name__ == "__main__":
    unittest.main()
