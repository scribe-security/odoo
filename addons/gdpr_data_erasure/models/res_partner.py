from odoo import models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def clear_personal_data(self):
        self.write({
            'name': False,
            'email': False,
            'phone': False,
            'street': False,
            'city': False,
            'zip': False,
            'state_id': False,
            'country_id': False,
        })
        # Remove attachments linked to this partner
        self.env['ir.attachment'].search([
            ('res_model', '=', self._name),
            ('res_id', 'in', self.ids),
        ]).unlink()
