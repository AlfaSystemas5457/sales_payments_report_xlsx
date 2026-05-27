import base64
import io
import xlsxwriter

from odoo import _, fields, models
from odoo.exceptions import UserError


class SalePaymentReportWizard(models.TransientModel):
    _name = "sale.payment.report.wizard"
    _description = "Asistente de Reporte de Pagos"

    date_start = fields.Date(
        string="Fecha de Inicio", default=fields.Date.context_today
    )
    date_end = fields.Date(string="Fecha de Fin", default=fields.Date.context_today)

    sale_payment_method_ids = fields.Many2many(
        "catalogo.forma.pago", string="Forma de pago"
    )
    generated_xlsx_file = fields.Binary(string="Reporte XLSX Generado")

    def action_generate_xlsx_report(self):
        return self._generate_sale_report()

    def _get_base_domain(self):
        domain = [("state", "not in", ["draft", "cancel"])]
        if self.date_start:
            domain += [("date_order", ">=", self.date_start)]
        if self.date_end:
            domain += [("date_order", "<=", self.date_end)]
        if self.sale_payment_method_ids:
            domain += [("forma_pago_id", "in", self.sale_payment_method_ids.ids)]
        return domain

    def _generate_sale_report(self):
        domain = self._get_base_domain()
        orders = self.env["sale.order"].sudo().search(domain, order="date_order DESC")

        if not orders:
            raise UserError(
                _(
                    "No se encontraron órdenes de venta para el rango de fechas especificado."
                )
            )

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet("Ventas")

        bold = workbook.add_format({"bold": True})
        date_format = workbook.add_format({"num_format": "dd-mm-yyyy"})

        headers = [
            "Pedido",
            "Cliente",
            "Fecha",
            "Moneda",
            "Total",
            "Forma de pago CFDI",
            "Método de pago CFDI",
        ]
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, bold)

        row = 1
        for order in orders:
            worksheet.write(row, 0, order.name)
            worksheet.write(row, 1, order.partner_id.name if order.partner_id else "")
            worksheet.write(
                row,
                2,
                order.date_order.strftime("%Y-%m-%d") if order.date_order else "",
                date_format,
            )
            worksheet.write(row, 3, order.currency_id.name if order.currency_id else "")
            worksheet.write(row, 4, order.amount_total)
            worksheet.write(
                row, 5, order.forma_pago_id.display_name if order.forma_pago_id else ""
            )
            worksheet.write(
                row,
                6,
                order.methodo_pago if order.methodo_pago else "",
            )
            row += 1

        if row == 1:
            raise UserError(
                _(
                    "No se encontraron registros de pago para el rango de fechas especificado."
                )
            )

        workbook.close()
        output.seek(0)

        self.generated_xlsx_file = base64.b64encode(output.getvalue())

        return {
            "type": "ir.actions.act_url",
            "target": "new",
            "url": "/web/content?model=sale.payment.report.wizard"
            "&field=generated_xlsx_file"
            "&download=true"
            "&filename={filename}"
            "&id={record_id}".format(
                filename=f'Reporte de Ventas {fields.Date.today().strftime("%d-%b-%Y")}.xlsx',
                record_id=self.id,
            ),
        }
