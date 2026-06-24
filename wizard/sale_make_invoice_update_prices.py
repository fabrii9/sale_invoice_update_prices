# -*- coding: utf-8 -*-
from odoo import _, fields, models
from odoo.exceptions import UserError


class SaleMakeInvoiceUpdatePrices(models.TransientModel):
    _name = 'sale.make.invoice.update.prices'
    _description = "Crear factura con precios actualizados"

    sale_order_ids = fields.Many2many(
        'sale.order',
        default=lambda self: self.env.context.get('active_ids'),
        required=True,
    )
    deduct_down_payments = fields.Boolean(
        string="Descontar anticipos",
        default=True,
        help="Si está marcado, se descontarán los anticipos de la factura.",
    )

    def create_invoices(self):
        """Crea borrador(es) de factura para los pedidos de venta seleccionados.

        Los pedidos que compartan la misma compañía, dirección de facturación,
        moneda y posición fiscal se consolidan en una única factura, y el
        precio unitario de cada línea se recalcula desde la tarifa vigente.
        """
        self.ensure_one()
        if not self.sale_order_ids:
            raise UserError(_("Por favor seleccione al menos un pedido de venta para facturar."))

        invoices = self.sale_order_ids.with_context(
            sale_invoice_update_prices=True,
        )._create_invoices(final=self.deduct_down_payments, grouped=False)

        if not invoices:
            raise UserError(_("No hay nada para facturar en los pedidos seleccionados."))

        return self.sale_order_ids.action_view_invoice(invoices=invoices)
