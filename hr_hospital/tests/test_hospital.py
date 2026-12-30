from dateutil.relativedelta import relativedelta

from odoo import Command, fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestHospital(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.doctor_user = cls._create_user('test_doctor', 'group_hospital_doctor')
        cls.intern_user = cls._create_user('test_intern', 'group_hospital_intern')
        cls.intern_category = cls.env['hospital.doctor.category'].create(
            {'name': 'Test intern category', 'is_intern': True})

        doctors = cls.env['hospital.doctor']
        cls.doctor = doctors.create(
            {'name': 'Doctor', 'user_id': cls.doctor_user.id})
        cls.intern = doctors.create({
            'name': 'Intern',
            'user_id': cls.intern_user.id,
            'category_id': cls.intern_category.id,
            'mentor_id': cls.doctor.id,
        })
        cls.other_doctor = doctors.create({'name': 'Other doctor'})
        cls.patient = cls.env['hospital.patient'].create({'name': 'Patient'})

    @classmethod
    def _create_user(cls, login, group):
        return cls.env['res.users'].create({
            'name': login,
            'login': login,
            'group_ids': [Command.set([cls.env.ref(f'hr_hospital.{group}').id])],
        })

    def _create_visit(self, doctor, **values):
        return self.env['hospital.visit'].create({
            'doctor_id': doctor.id,
            'patient_id': self.patient.id,
            'planned_datetime': '2027-01-10 10:00:00',
            **values,
        })

    def test_write_protects_done_visit(self):
        """write(): a completed visit cannot be rescheduled or archived."""
        visit = self._create_visit(self.doctor, state='done')
        as_doctor = visit.with_user(self.doctor_user)
        with self.assertRaises(UserError):
            as_doctor.write({'planned_datetime': '2027-02-01 10:00:00'})
        with self.assertRaises(UserError):
            as_doctor.write({'active': False})

        planned = self._create_visit(self.doctor).with_user(self.doctor_user)
        planned.write({'planned_datetime': '2027-02-01 10:00:00'})
        self.assertEqual(
            planned.planned_datetime, fields.Datetime.to_datetime('2027-02-01 10:00:00'))

    def test_unlink_except_done(self):
        """_unlink_except_done(): only not completed visits can be deleted."""
        done = self._create_visit(self.doctor, state='done')
        with self.assertRaises(UserError):
            done.unlink()
        planned = self._create_visit(self.doctor)
        planned.unlink()
        self.assertFalse(planned.exists())

    def test_compute_age(self):
        """_compute_age(): full years, zero without a birth date."""
        today = fields.Date.context_today(self.patient)
        self.patient.birth_date = today - relativedelta(years=30, days=1)
        self.assertEqual(self.patient.age, 30)
        self.patient.birth_date = today - relativedelta(years=30, days=-1)
        self.assertEqual(self.patient.age, 29)
        self.patient.birth_date = False
        self.assertEqual(self.patient.age, 0)

    def test_check_mentor_not_intern(self):
        """_check_mentor_not_intern(): an intern cannot be a mentor."""
        with self.assertRaises(ValidationError):
            self.other_doctor.mentor_id = self.intern

    def test_visit_access_by_role(self):
        """Record rules: who sees and edits which visits."""
        own = self._create_visit(self.doctor)
        interns = self._create_visit(self.intern)
        foreign = self._create_visit(self.other_doctor)
        all_three = [('id', 'in', (own + interns + foreign).ids)]

        visits = self.env['hospital.visit']
        self.assertEqual(
            visits.with_user(self.doctor_user).search(all_three), own + interns)
        self.assertEqual(
            visits.with_user(self.intern_user).search(all_three), interns)
        values = {'patient_id': self.patient.id,
                  'planned_datetime': '2027-01-11 10:00:00'}
        intern_visits = visits.with_user(self.intern_user)
        self.assertTrue(intern_visits.create({**values, 'doctor_id': self.intern.id}))
        with self.assertRaises(AccessError):
            intern_visits.create({**values, 'doctor_id': self.other_doctor.id})
        with self.assertRaises(AccessError):
            foreign.with_user(self.doctor_user).write({'state': 'cancelled'})
