from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from github_stats import Queries


class QueryRestTests(IsolatedAsyncioTestCase):
    path = "/repos/example/empty/stats/contributors"

    async def test_no_content_skips_json_and_fallback(self):
        session = AsyncMock()
        session.get.return_value.status = 204
        session.get.return_value.json.side_effect = ValueError("No JSON body")
        queries = Queries("example", "", session)

        with patch("github_stats.requests.get") as fallback:
            self.assertEqual(await queries.query_rest(self.path), {})

        session.get.assert_awaited_once()
        session.get.return_value.json.assert_not_awaited()
        fallback.assert_not_called()

    async def test_no_content_from_fallback_stops_retries(self):
        session = AsyncMock()
        session.get.side_effect = OSError("connection failed")
        queries = Queries("example", "", session)

        with patch("github_stats.requests.get") as fallback:
            fallback.return_value.status_code = 204
            self.assertEqual(await queries.query_rest(self.path), {})

        session.get.assert_awaited_once()
        fallback.assert_called_once()
        fallback.return_value.json.assert_not_called()
