from odoo import http
from odoo.http import request


class GDPRController(http.Controller):
    @http.route('/gdpr/data_erasure/<int:partner_id>', type='json', auth='user', methods=['DELETE'])
    def data_erasure(self, partner_id, **kwargs):
        partner = request.env['res.partner'].sudo().browse(partner_id)
        if not partner.exists():
            return {'error': 'Partner not found'}
        partner.clear_personal_data()
        request.env['ir.logging'].sudo().create({
            'name': 'GDPR Data Erasure',
            'type': 'server',
            'dbname': request.env.cr.dbname,
            'message': f'GDPR erasure requested for partner {partner_id}',
            'level': 'INFO',
        })
        return {'status': 'success'}
