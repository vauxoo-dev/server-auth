# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
from odoo import api, models
from odoo.http import request
from odoo.http.session import SessionExpiredException, save_session, session_store
from odoo.tools.misc import submap


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    @classmethod
    def _authenticate(cls, endpoint):
        if not (
            request
            and request.session
            and request.session.uid
            and not request.env["res.users"].browse(request.session.uid)._is_public()
            and request.env.user._auth_timeout_check()
        ):
            return super()._authenticate(endpoint=endpoint)
        safe_context = submap(request.env.context, ("lang", "tz", "website_id"))
        safe_context.update(request.session.context)
        request.env = api.Environment(request.env.cr, None, safe_context)
        try:
            res = super()._authenticate(endpoint=endpoint)
        except SessionExpiredException:
            request.session.should_rotate = False
            save_session(request)
            raise
        if not request.session.can_save:
            session_store().save(request.session)
        return res
