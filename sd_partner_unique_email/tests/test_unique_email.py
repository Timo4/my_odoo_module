from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestUniqueEmail(TransactionCase):
    """Tests of the unique email constraint."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partners = cls.env['res.partner']
        cls.first = cls.partners.create(
            {'name': 'First', 'email': 'unique.test@mycompany.org'})

    def test_duplicate_on_create(self):
        with self.assertRaises(ValidationError):
            self.partners.create(
                {'name': 'Second', 'email': ' Unique.Test@MyCompany.org '})

    def test_duplicate_on_write_and_archived(self):
        self.first.active = False
        second = self.partners.create({'name': 'Second'})
        with self.assertRaises(ValidationError):
            second.email = 'unique.test@mycompany.org'

    def test_empty_and_copy(self):
        self.partners.create([{'name': 'No email 1'}, {'name': 'No email 2'}])
        self.assertFalse(self.first.copy().email)
