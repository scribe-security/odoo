# GDPR Compliance Report: Data Deletion Requirement

This report evaluates the repository against **GDPR Article 17 – Right to Erasure ("Right to be Forgotten")** requirements:
**delete personal data upon request**. The analysis follows the standard compliance checklist defined in `compliance/gdpr/requirements/standard_req__data_deletion.md`.

---

## Step 1: Identify Personal Data Models

Primary models storing personal data were identified in the codebase:

- **`res.partner`** (contacts, customers)
  ```python
  class ResPartner(models.Model):
      _name = 'res.partner'
      _description = 'Contact'
      # Personal fields:
      name = fields.Char(...)
      email = fields.Char()
      phone = fields.Char()
      street, city, zip, state_id, country_id = fields.Char(), fields.Char(), fields.Char(), fields.Many2one(...), fields.Many2one(...)
  ```
  *(from `odoo/addons/base/models/res_partner.py:184-280`)*

- **`res.users`** (system users linked to partners)
  ```python
  class ResUsers(models.Model):
      _name = 'res.users'
      _inherits = {'res.partner': 'partner_id'}
      login = fields.Char(required=True)
      password = fields.Char(compute='_compute_password', ...)
      email = fields.Char()
      name = fields.Char()
      phone = fields.Char()
  ```
  *(from `odoo/addons/base/models/res_users.py:155-240`)*

- **`hr.employee`** (employee records with personal details)
  ```python
  class HrEmployee(models.Model):
      _name = 'hr.employee'
      work_email = fields.Char(...)
      private_email = fields.Char(...)
      phone = fields.Char(related='user_id.phone')
      private_phone = fields.Char(...)
      birthday = fields.Date(...)
  ```
  *(from `addons/hr/models/hr_employee.py:90-140`)*

Other models (e.g., `mail.message`, attachments) also contain personal data, but core user/contact/employee models are the primary focus for deletion.

---

## Step 2: Search for Deletion/Anonymization Mechanisms

**Findings:**

- **Email anonymization helper** (hides parts of email addresses):
  ```python
  def email_anonymize(normalized_email, *, redact_domain=False):
      # Mask local-part and optionally domain
      ...
  ```
  *(from `odoo/tools/mail.py:886-914`)*

- **`data_recycle` module** provides scheduled archive/unlink functionality based on age:
  ```python
  class Data_RecycleModel(models.Model):
      _name = 'data_recycle.model'
      # Defines domain/time_field for automatic/manual deletion
      recycle_action = fields.Selection([('archive','Archive'),('unlink','Delete')], ...)
      def _recycle_records(self, ...):
          # Creates records to recycle (archive/unlink)
          ...
  ```
  *(from `addons/data_recycle/models/data_recycle_model.py`)*

No user-triggered endpoint or wizard for on-demand personal data deletion (e.g., `delete_user`, `erase_account`) was found.

---

## Step 3: Deletion Cascade and Completeness

The `data_recycle` implementation covers only primary record unlink/archive in the database for pre-configured models. It does **not**:

- Purge related attachments, logs, cache entries, or backups.
- Provide recursive cleanup of third-party or external stores.

No mechanism exists to remove stale personal data from logs, backups, or caches on user request.

---

## Step 4: Documentation and Policies

No policy or documentation files describing data retention/deletion procedures were found (e.g., `PRIVACY.md`, `GDPR.md`, `COMPLIANCE.md`, or similar under `docs/`).

---

## Step 5: Testability / Simulation

- **Data recycle tests** simulate automatic/manual archive/unlink flows:
  *(from `addons/data_recycle/tests/test_data_recycle.py`)*

  ```python
  class TestDataRecycle(TransactionCase):
      def test_recycle_unlink(self):
          self.recycle_model.recycle_action = 'unlink'
          self.recycle_model._recycle_records()
          self.recycle_model.recycle_record_ids.action_validate()
          self.assertFalse(self.old_servers.exists())
  ```

- **Email anonymization tests** exist for `email_anonymize`:
  *(from `odoo/addons/base/tests/test_mail.py:900-924`)*

No tests cover user-requested deletion of personal data or end-to-end verification of a "right to be forgotten" flow.

---

## Overall Compliance Assessment

| Criterion                                      | Status               |
|-----------------------------------------------:|:---------------------|
| Data deletion mechanism exists                | ❌ Not user-triggered |
| Deletion completeness/cascade                 | ⚠️ Partial (DB only)  |
| User-triggerable deletion                     | ❌ Absent             |
| Verifiability / audit                         | ❌ Absent             |
| Retention periods defined                     | ❌ Absent             |
| No irreversible backups/logs                  | ⚠️ Unknown/Absent     |
| Documentation (policies)                      | ❌ Absent             |
| Automated tests for deletion                  | ⚠️ Partial (cron)     |

**Compliance Level:** ❌ **Non-Compliant** — no clear deletion process exists for user-request data erasure.

---

## Recommendations

1. **Implement a user-request deletion API/UI** to trigger erasure of personal data on demand (e.g., `DELETE /api/user/{id}`).
2. **Extend deletion cascade** to related records (attachments, mail logs, caches, backups) or mark them for expiration.
3. **Introduce retention-period configuration** (e.g., in `ir.config_parameter`) and document default values.
4. **Add audit logging** for deletion events (who requested, when, what was removed).
5. **Publish documentation** on data retention and deletion procedures (`GDPR.md` or `docs/PRIVACY.md`).
6. **Create automated tests** to simulate a full data erasure flow and verify no residual personal data remains.

7. **Example Code Fix**: A minimal implementation of a user-triggered GDPR data erasure endpoint
   and corresponding model method is provided below.

### Suggested Code Implementation

```python
# my_module/controllers/gdpr_controller.py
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

# my_module/models/res_partner.py
from odoo import models, fields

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
```

---

*Report generated based on `compliance/gdpr/requirements/standard_req__data_deletion.md` analysis.*
