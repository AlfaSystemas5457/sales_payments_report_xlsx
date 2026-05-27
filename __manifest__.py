{
    "name": "Reporte de Pagos Ventas (XLSX)",
    "version": "19.0.1.0",
    "description": "Genere un reporte XLSX para los métodos de pago en ventas (sale.order) y POS.",
    "summary": "Reporte de Métodos de Pago | Exportación XLSX de Pagos | Reporte de Ventas y POS",
    "category": "Sales",
    "license": "OPL-1",
    "author": "DGV",
    "depends": ["sale", "payment", "cdfi_invoice"],
    "data": [
        "security/ir.model.access.csv",
        "wizard/sale_payment_report_wizard.xml",
    ],
    "installable": True,
}
