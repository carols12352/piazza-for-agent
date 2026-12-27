import unittest, tempfile, time, json, threading, requests
from pathlib import Path
from unittest.mock import Mock, patch
from piazza_agent import personal as p, bridge, mcp_personal as m


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        m.folder_path = Path(self.tmp.name)
        p.pending = m.folder_path / "pending"
        p.draft.clear()
        self.status = dict(
            id="me", networks=[dict(id="c1", name="Physics", folders=["exam"])]
        )
        self.client = Mock()
        self.client.status.return_value = self.status
        self.client.resolve.return_value = dict(id="c1")
        self.client.get_user_status.return_value = self.status
        self.net = self.client.network.return_value
        self.net.create_post.return_value = {"nr": 11}
        p.session.update(uid="me", courses=bridge.courses(self.status), name="me")
        p.wanted = False
        with patch.object(m, "client", self.client), patch.object(p, "openpage"):
            m.stage("c1", "exam", "Exam", "a <script> & b")
            p.tick()
        self.ticket = p.draft["ticket"]

    def test_publish(self):
        with patch.object(
            p, "execute", side_effect=lambda q: bridge.action(self.client, q, None)
        ):
            self.assertNotIn("<script>", p.page())
            with self.assertRaises(ValueError):
                p.act(dict(op="send", ticket=self.ticket))
            self.net.create_post.assert_not_called()
            self.assertEqual(p.submit(self.ticket), "11")
            with self.assertRaises(ValueError):
                p.submit(self.ticket)
            self.net.create_post.assert_called_once_with(
                "question",
                ["exam"],
                "Exam",
                "<p>a &lt;script&gt; &amp; b</p>",
                anonymous=False,
                is_private=False,
            )

    def test_expired(self):
        p.draft["expires"] = 0
        with self.assertRaises(ValueError):
            p.submit(self.ticket)

    def test_cancel(self):
        p.act(dict(op="cancel", ticket=self.ticket))
        with self.assertRaises(ValueError):
            p.submit(self.ticket)

    def test_changed(self):
        self.status["id"] = "other"
        with patch.object(
            p, "execute", side_effect=lambda q: bridge.action(self.client, q, None)
        ):
            with self.assertRaises(ValueError):
                p.submit(self.ticket)
        self.net.create_post.assert_not_called()

    def test_network(self):
        with patch.object(p, "execute", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                p.submit(self.ticket)
            with self.assertRaises(ValueError):
                p.submit(self.ticket)

    def test_read(self):
        self.net.get_feed.return_value = {"feed": [{"nr": 12, "subject": "Exam"}]}
        self.net.get_post.return_value = {
            "history": [{"content": "Test"}],
            "children": [{"type": "i_answer", "history": [{"content": "Yes"}]}],
        }
        with patch.object(
            p, "execute", side_effect=lambda q: bridge.action(self.client, q, None)
        ):
            self.assertIn("@12", p.act(dict(op="feed", course="c1")))
            self.assertIn("Yes", p.act(dict(op="read", course="c1", number="12")))

    def test_confirm_from_browser_sends_once(self):
        http = p.ThreadingHTTPServer(("127.0.0.1", 0), p.Handler)
        p.host = "127.0.0.1:" + str(http.server_port)
        p.origin = "http://" + p.host
        threading.Thread(target=http.serve_forever, daemon=True).start()
        try:
            data = dict(op="send", ticket=self.ticket, agree="yes")
            with patch.object(p, "execute", side_effect=lambda q: bridge.action(self.client, q, None)):
                response = requests.post(p.origin + p.token, headers={"Origin": p.origin}, data=data)
                self.assertIn("Piazza returned post ID 11", response.text)
                self.assertEqual(self.net.create_post.call_count, 1)
                requests.post(p.origin + p.token, headers={"Origin": p.origin}, data=data)
                self.assertEqual(self.net.create_post.call_count, 1)
        finally:
            http.shutdown()
            http.server_close()

    def test_web(self):
        http = p.ThreadingHTTPServer(("127.0.0.1", 0), p.Handler)
        p.host = "127.0.0.1:" + str(http.server_port)
        p.origin = "http://" + p.host
        threading.Thread(target=http.serve_forever, daemon=True).start()
        try:
            url = p.origin + p.token
            self.assertEqual(requests.get(p.origin).status_code, 404)
            for origin, code in [("https://example.com", 403), (p.origin, 200)]:
                self.assertEqual(
                    requests.post(
                        url,
                        headers={"Origin": origin},
                        data=dict(op="cancel", ticket=self.ticket),
                    ).status_code,
                    code,
                )
            self.assertFalse(p.draft)
        finally:
            http.shutdown()
            http.server_close()
