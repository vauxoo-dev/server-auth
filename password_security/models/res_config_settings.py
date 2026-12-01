# Copyright 2018 Modoolar <info@modoolar.com>
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl.html).
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    password_expiration = fields.Integer(
        string="Days",
        default=60,
        config_parameter="password_security.expiration_days",
        help="How many days until passwords expire",
    )
    password_minimum = fields.Integer(
        string="Minimum Hours",
        default=24,
        config_parameter="password_security.minimum_hours",
        help="Number of hours until a user may change password again",
    )
    password_history = fields.Integer(
        string="History",
        default=30,
        config_parameter="password_security.history",
        help="Disallow reuse of this many previous passwords - use negative "
        "number for infinite, or 0 to disable",
    )
    password_lower = fields.Integer(
        string="Lowercase",
        default=1,
        config_parameter="password_security.lower",
        help="Require number of lowercase letters",
    )
    password_upper = fields.Integer(
        string="Uppercase",
        default=1,
        config_parameter="password_security.upper",
        help="Require number of uppercase letters",
    )
    password_numeric = fields.Integer(
        string="Numeric",
        default=1,
        config_parameter="password_security.numeric",
        help="Require number of numeric digits",
    )
    password_special = fields.Integer(
        string="Special",
        default=1,
        config_parameter="password_security.special",
        help="Require number of unique special characters",
    )
