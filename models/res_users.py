# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = 'res.users'

    puede_facturar_precios_actualizados = fields.Boolean(
        string="Ver «Crear factura (precios actualizados)»",
        compute='_compute_puede_facturar_precios_actualizados',
        inverse='_inverse_puede_facturar_precios_actualizados',
        help="Si está tildado, el usuario ve el botón «Crear factura (precios actualizados)» "
             "en los pedidos de venta. Ese botón factura con la tarifa de hoy, no con el "
             "precio del pedido.",
    )

    def _grupo_precios_actualizados(self):
        return self.env.ref('sale_invoice_update_prices.group_invoice_update_prices')

    @api.depends('groups_id')
    def _compute_puede_facturar_precios_actualizados(self):
        grupo = self._grupo_precios_actualizados()
        for user in self:
            user.puede_facturar_precios_actualizados = grupo in user.groups_id

    def _inverse_puede_facturar_precios_actualizados(self):
        grupo = self._grupo_precios_actualizados()
        for user in self:
            tiene = grupo in user.groups_id
            if user.puede_facturar_precios_actualizados and not tiene:
                user.groups_id = [(4, grupo.id)]
            elif not user.puede_facturar_precios_actualizados and tiene:
                user.groups_id = [(3, grupo.id)]
