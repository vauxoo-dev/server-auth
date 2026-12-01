# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl.html).

from odoo.tests.common import TransactionCase


class TestResConfigSettings(TransactionCase):
    def test_settings_save_zero(self):
        """A rule saved as 0 on the settings page is stored and read back as 0"""
        icp = self.env["ir.config_parameter"].sudo()
        self.assertEqual(
            self.env["res.config.settings"].default_get(["password_numeric"])[
                "password_numeric"
            ],
            icp.get_int("password_security.numeric", default=1),
        )
        self.env["res.config.settings"].create({"password_numeric": 0}).execute()
        self.assertEqual(icp.get_int("password_security.numeric", default=1), 0)
        self.assertEqual(self.env["res.users"]._get_all_password_params()["numeric"], 0)
        settings = self.env["res.config.settings"].create({})
        self.assertEqual(settings.password_numeric, 0)
