# (c) 2015 ACSONE SA/NV, Dhinesh D
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import api, models

DELAY_KEY = "inactive_session_time_out_delay"
IGNORED_PATH_KEY = "inactive_session_time_out_ignored_url"


class IrConfigParameter(models.Model):
    _inherit = "ir.config_parameter"

    @api.model
    @api.ormcache("self.env.cr.dbname")
    def _auth_timeout_get_parameter_delay(self):
        return int(self.env["ir.config_parameter"].sudo().get_str(DELAY_KEY) or 7200)

    @api.model
    @api.ormcache("self.env.cr.dbname")
    def _auth_timeout_get_parameter_ignored_urls(self):
        urls = self.env["ir.config_parameter"].sudo().get_str(IGNORED_PATH_KEY, "")
        return urls.split(",")

    def write(self, vals):
        res = super().write(vals)
        if self.key in (DELAY_KEY, IGNORED_PATH_KEY):
            self.env.transaction.invalidate_ormcache()
        return res
