{
    "name": "Filtro de Segurança de Custo (Popup)",
    "summary": "Avisa antes de confirmar uma compra com preço absurdo (mais de 10 vezes o custo)",
    "version": "18.0.1.2.0",
    "category": "Inventory/Purchase",
    "author": "Ednilson Monteiro",
    "website": "https://github.com/EdnilsonMonteiro/odoo-addon-cost_security_filter",
    "license": "GPL-3",
    "depends": ["purchase", "stock", "stock_account"],
    "data": [
        "security/ir.model.access.csv",
        "wizard/cost_confirmation_wizard_view.xml",
    ],
    "installable": True,
    "application": True,
}
