# Copyright 2026 Ecosoft Co., Ltd. (https://ecosoft.co.th)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

import json
import os
import time
from datetime import timedelta

from odoo import fields
from odoo.http.session import session_store
from odoo.tests import HttpCase, JsonRpcException, new_test_user, tagged

from ..models.ir_config_parameter import DELAY_KEY


@tagged("post_install", "-at_install")
class TestSessionTimeoutHttp(HttpCase):
    def setUp(self):
        super().setUp()
        self.env["ir.config_parameter"].set_int(DELAY_KEY, 60)
        self.authenticate("admin", "admin")

    def _age_session_file(self, seconds):
        path = session_store().get_session_path(self.session.sid)
        past = time.time() - seconds
        os.utime(path, (past, past))
        return path

    def _assert_client_session_anonymous(self):
        sid = self.opener.cookies.get("session_id")
        self.assertTrue(os.path.exists(session_store().get_session_path(sid)))
        session = session_store().get(sid)
        self.assertIsNone(session.uid)
        self.assertEqual(session.db, self.env.cr.dbname)
        return sid

    def _assert_next_request_redirected_to_login(self):
        res = self.url_open("/odoo", allow_redirects=False)
        self.assertEqual(res.status_code, 303)
        self.assertIn("/web/login", res.headers["Location"])

    def test_active_session_kept(self):
        path = self._age_session_file(30)
        aged_mtime = os.path.getmtime(path)
        self.make_jsonrpc_request("/web/session/check")
        self.assertGreater(os.path.getmtime(path), aged_mtime)

    def test_inactive_session_logged_out(self):
        self._age_session_file(120)
        res = self.url_open("/web/webclient/load_menus", allow_redirects=False)
        self.assertEqual(res.status_code, 303)
        self.assertIn("/web/login", res.headers["Location"])
        sid = self._assert_client_session_anonymous()
        self.assertEqual(sid, self.session.sid)
        self._assert_next_request_redirected_to_login()

    def test_inactive_session_jsonrpc_refused(self):
        self._age_session_file(120)
        with self.assertRaises(JsonRpcException) as error:
            self.make_jsonrpc_request("/web/session/get_session_info")
        self.assertEqual(error.exception.code, 100)
        sid = self._assert_client_session_anonymous()
        self.assertEqual(sid, self.session.sid)
        self._assert_next_request_redirected_to_login()

    def test_inactive_session_login_page_reachable(self):
        self._age_session_file(120)
        res = self.url_open("/web/login", allow_redirects=False)
        self.assertEqual(res.status_code, 200)
        self.assertNotEqual(self._assert_client_session_anonymous(), self.session.sid)

    def test_inactive_session_public_route_served(self):
        self._age_session_file(120)
        res = self.url_open("/web/webclient/translations", allow_redirects=False)
        self.assertEqual(res.status_code, 200)
        self.assertNotEqual(self._assert_client_session_anonymous(), self.session.sid)

    def test_inactive_session_logout(self):
        self._age_session_file(120)
        res = self.url_open(
            "/web/session/logout",
            data={"csrf_token": self.csrf_token()},
            allow_redirects=False,
        )
        self.assertEqual(res.status_code, 303)
        self.assertNotIn("/web/login", res.headers["Location"])
        self.assertNotEqual(self._assert_client_session_anonymous(), self.session.sid)

    def test_inactive_session_bearer_request_served(self):
        api_user = new_test_user(self.env, "auth_session_timeout_api")
        key = (
            self.env["res.users.apikeys"]
            .with_user(api_user)
            ._generate(
                "rpc", "test rpc key", fields.Datetime.now() + timedelta(hours=1)
            )
        )
        self._age_session_file(120)
        res = self.url_open(
            "/json/2/res.users/read",
            data=json.dumps({"ids": [api_user.id], "fields": ["login"]}),
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            allow_redirects=False,
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()[0]["login"], api_user.login)
        sid = self._assert_client_session_anonymous()
        self.assertEqual(sid, self.session.sid)
        self._assert_next_request_redirected_to_login()
