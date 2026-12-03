from odoo import api, fields, models


class LibraryBook(models.Model):
    _name = "library.book"
    _inherit = ["mail.thread"]
    _description = "Book"
    _sql_constraints = [("isbn_uniq", "unique(isbn)", "ISBN must be unique")]

    name = fields.Char(required=True)
    isbn = fields.Char()
    state = fields.Selection([("draft", "Draft"), ("available", "Available")], default="draft")
    pages = fields.Integer(group_operator="sum")

    def name_get(self):
        return [(b.id, "%s (%s)" % (b.name, b.isbn)) for b in self]

    @api.depends("id")
    def _compute_label(self):
        for book in self:
            book.label = book._cr.dbname
