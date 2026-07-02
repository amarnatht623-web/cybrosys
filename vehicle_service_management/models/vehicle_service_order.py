# -*- coding: utf-8 -*-
from odoo import fields, models, api
from odoo.exceptions import ValidationError, UserError


class VehicleServiceOrder(models.Model):
    """Main model for Vehicle Service Orders.

    Manages the complete service workflow:
    Draft → Inspection → In Progress → Completed → Delivered
    with optional Cancelled state.
    """
    _name = 'vehicle.service.order'
    _description = 'Vehicle Service Order'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'service_date desc, id desc'

    # ─────────────────────────────────────────────
    # Basic Info
    # ─────────────────────────────────────────────
    name = fields.Char(
        string='Order Reference',
        required=True,
        copy=False,
        readonly=True,
        default='New',
        tracking=True,
    )
    customer_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
        tracking=True,
    )
    phone = fields.Char(
        related='customer_id.phone',
        string='Phone',
        store=True,
    )

    # ─────────────────────────────────────────────
    # Vehicle Info
    # ─────────────────────────────────────────────
    vehicle_number = fields.Char(
        string='Vehicle Number',
        required=True,
        tracking=True,
    )
    vehicle_brand = fields.Selection(
        [
            ('maruti', 'Maruti Suzuki'),
            ('hyundai', 'Hyundai'),
            ('tata', 'Tata'),
            ('honda', 'Honda'),
            ('toyota', 'Toyota'),
            ('mahindra', 'Mahindra'),
            ('kia', 'Kia'),
            ('ford', 'Ford'),
            ('volkswagen', 'Volkswagen'),
            ('bmw', 'BMW'),
            ('mercedes', 'Mercedes-Benz'),
            ('audi', 'Audi'),
            ('other', 'Other'),
        ],
        string='Vehicle Brand',
        required=True,
    )
    vehicle_model = fields.Char(string='Vehicle Model', required=True)
    fuel_type = fields.Selection(
        [
            ('petrol', 'Petrol'),
            ('diesel', 'Diesel'),
            ('cng', 'CNG'),
            ('electric', 'Electric'),
            ('hybrid', 'Hybrid'),
        ],
        string='Fuel Type',
        required=True,
    )

    # ─────────────────────────────────────────────
    # Dates & Service Info
    # ─────────────────────────────────────────────
    service_date = fields.Date(
        string='Service Date',
        default=fields.Date.today,
        required=True,
        tracking=True,
    )
    delivery_date = fields.Date(
        string='Expected Delivery Date',
        tracking=True,
    )
    service_type = fields.Selection(
        [
            ('general', 'General Service'),
            ('oil_change', 'Oil Change'),
            ('brake', 'Brake Service'),
            ('ac', 'AC Service'),
            ('tyre', 'Tyre Replacement'),
            ('electrical', 'Electrical'),
            ('body', 'Body Work'),
            ('periodic', 'Periodic Maintenance'),
            ('custom', 'Custom'),
        ],
        string='Service Type',
        required=True,
    )
    complaint = fields.Text(string='Customer Complaint / Remarks')

    # ─────────────────────────────────────────────
    # Staff
    # ─────────────────────────────────────────────
    advisor_id = fields.Many2one(
        'hr.employee',
        string='Service Advisor',
        tracking=True,
    )
    mechanic_id = fields.Many2one(
        'hr.employee',
        string='Mechanic',
        tracking=True,
    )

    # ─────────────────────────────────────────────
    # Amounts
    # ─────────────────────────────────────────────
    estimated_amount = fields.Float(
        string='Estimated Amount',
        tracking=True,
    )
    service_total = fields.Float(
        string='Service Total',
        compute='_compute_totals',
        store=True,
    )
    spare_parts_total = fields.Float(
        string='Spare Parts Total',
        compute='_compute_totals',
        store=True,
    )
    total_amount = fields.Float(
        string='Total Amount',
        compute='_compute_totals',
        store=True,
        tracking=True,
    )

    # ─────────────────────────────────────────────
    # State
    # ─────────────────────────────────────────────
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('inspection', 'Inspection'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('delivered', 'Delivered'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )

    # ─────────────────────────────────────────────
    # Relational Lines
    # ─────────────────────────────────────────────
    service_line_ids = fields.One2many(
        'vehicle.service.line',
        'order_id',
        string='Service Lines',
    )
    spare_part_line_ids = fields.One2many(
        'vehicle.spare.part.line',
        'order_id',
        string='Spare Part Lines',
    )
    payment_ids = fields.One2many(
        'vehicle.payment',
        'service_order_id',
        string='Payments',
    )
    invoice_id = fields.Many2one(
        'account.move',
        string='Invoice',
        copy=False,
    )

    # ─────────────────────────────────────────────
    # Smart Button Counts
    # ─────────────────────────────────────────────
    service_line_count = fields.Integer(
        string='# Services',
        compute='_compute_counts',
    )
    spare_part_count = fields.Integer(
        string='# Spare Parts',
        compute='_compute_counts',
    )
    payment_count = fields.Integer(
        string='# Payments',
        compute='_compute_counts',
    )
    payment_done = fields.Boolean(
        string='Payment Completed',
        compute='_compute_payment_done',
        store=True,
    )

    # ─────────────────────────────────────────────
    # Computed Fields
    # ─────────────────────────────────────────────
    @api.depends('service_line_ids.subtotal', 'spare_part_line_ids.subtotal')
    def _compute_totals(self):
        """Compute service total, spare parts total and grand total."""
        for order in self:
            order.service_total = sum(order.service_line_ids.mapped('subtotal'))
            order.spare_parts_total = sum(order.spare_part_line_ids.mapped('subtotal'))
            order.total_amount = order.service_total + order.spare_parts_total

    def _compute_counts(self):
        """Compute smart button counts."""
        for order in self:
            order.service_line_count = len(order.service_line_ids)
            order.spare_part_count = len(order.spare_part_line_ids)
            order.payment_count = len(order.payment_ids)

    @api.depends('payment_ids.amount', 'total_amount')
    def _compute_payment_done(self):
        """Check whether total payments cover total amount."""
        for order in self:
            paid = sum(order.payment_ids.mapped('amount'))
            order.payment_done = paid >= order.total_amount and order.total_amount > 0

    # ─────────────────────────────────────────────
    # ORM Overrides
    # ─────────────────────────────────────────────
    @api.model_create_multi
    def create(self, vals_list):
        """Assign sequence on creation."""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'vehicle.service.order'
                ) or 'New'
        return super().create(vals_list)

    # ─────────────────────────────────────────────
    # Constraints
    # ─────────────────────────────────────────────
    @api.constrains('vehicle_number', 'state')
    def _check_unique_vehicle_number(self):
        """Vehicle number must be unique among active (non-cancelled/delivered) orders."""
        for order in self:
            if order.state not in ('cancelled', 'delivered'):
                duplicate = self.search([
                    ('vehicle_number', '=', order.vehicle_number),
                    ('state', 'not in', ['cancelled', 'delivered']),
                    ('id', '!=', order.id),
                ])
                if duplicate:
                    raise ValidationError(
                        f"Vehicle number '{order.vehicle_number}' already has an active "
                        f"service order: {duplicate[0].name}."
                    )

    @api.constrains('service_date', 'delivery_date')
    def _check_delivery_date(self):
        """Delivery date cannot be before service date."""
        for order in self:
            if order.delivery_date and order.service_date:
                if order.delivery_date < order.service_date:
                    raise ValidationError(
                        "Delivery date cannot be earlier than the service date."
                    )

    @api.constrains('estimated_amount')
    def _check_estimated_amount(self):
        """Estimated amount cannot be negative."""
        for order in self:
            if order.estimated_amount < 0:
                raise ValidationError("Estimated amount cannot be negative.")

    # ─────────────────────────────────────────────
    # Workflow Buttons
    # ─────────────────────────────────────────────
    def action_inspection(self):
        """Draft → Inspection."""
        for order in self:
            order.state = 'inspection'

    def action_start_service(self):
        """Inspection → In Progress."""
        for order in self:
            order.state = 'in_progress'

    def action_complete(self):
        """In Progress → Completed.
        Validates stock availability for spare parts and deducts stock.
        """
        for order in self:
            # Stock validation and deduction
            order._validate_and_deduct_stock()
            order.state = 'completed'

    def action_deliver(self):
        """Completed → Delivered.
        Requires payment to be completed and invoice to be posted.
        Sends delivery email to customer.
        """
        for order in self:
            # Check payment
            paid = sum(order.payment_ids.mapped('amount'))
            if paid < order.total_amount:
                raise UserError(
                    "Cannot deliver: total payment (₹%.2f) is less than "
                    "the order total (₹%.2f). Please record full payment first."
                    % (paid, order.total_amount)
                )
            # Check invoice posted
            if not order.invoice_id or order.invoice_id.state != 'posted':
                raise UserError(
                    "Cannot deliver: invoice must be confirmed/posted before delivery. "
                    "Please generate and confirm the invoice first."
                )
            order.state = 'delivered'
            # Send delivery email
            order._send_delivery_email()

    def action_cancel(self):
        """Any → Cancelled."""
        for order in self:
            order.state = 'cancelled'

    # ─────────────────────────────────────────────
    # Invoice Generation
    # ─────────────────────────────────────────────
    def action_generate_invoice(self):
        """Create an account.move (customer invoice) with service and spare part lines."""
        self.ensure_one()
        if self.invoice_id:
            # Already has invoice — open it
            return self._open_invoice_action()

        lines = []
        # Service lines
        for line in self.service_line_ids:
            lines.append((0, 0, {
                'product_id': line.product_id.id,
                'name': line.description or line.product_id.name,
                'quantity': line.quantity,
                'price_unit': line.unit_price,
            }))
        # Spare part lines
        for line in self.spare_part_line_ids:
            lines.append((0, 0, {
                'product_id': line.product_id.id,
                'name': line.product_id.name,
                'quantity': line.quantity,
                'price_unit': line.unit_price,
            }))

        if not lines:
            raise UserError(
                "Cannot generate invoice: no service lines or spare part lines found."
            )

        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.customer_id.id,
            'invoice_date': fields.Date.today(),
            'invoice_origin': self.name,
            'invoice_line_ids': lines,
        })
        self.invoice_id = invoice
        return self._open_invoice_action()

    def _open_invoice_action(self):
        """Return an action to open the linked invoice form."""
        return {
            'name': 'Customer Invoice',
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': self.invoice_id.id,
            'target': 'current',
        }

    # ─────────────────────────────────────────────
    # Smart Button Actions
    # ─────────────────────────────────────────────
    def action_view_service_lines(self):
        """Open service lines list for this order."""
        return {
            'name': 'Service Lines',
            'type': 'ir.actions.act_window',
            'res_model': 'vehicle.service.line',
            'view_mode': 'list,form',
            'domain': [('order_id', '=', self.id)],
            'context': {'default_order_id': self.id},
        }

    def action_view_spare_parts(self):
        """Open spare part lines list for this order."""
        return {
            'name': 'Spare Parts',
            'type': 'ir.actions.act_window',
            'res_model': 'vehicle.spare.part.line',
            'view_mode': 'list,form',
            'domain': [('order_id', '=', self.id)],
            'context': {'default_order_id': self.id},
        }

    def action_view_payments(self):
        """Open payments list for this order."""
        return {
            'name': 'Payments',
            'type': 'ir.actions.act_window',
            'res_model': 'vehicle.payment',
            'view_mode': 'list,form',
            'domain': [('service_order_id', '=', self.id)],
            'context': {'default_service_order_id': self.id},
        }

    def action_view_invoice(self):
        """Open linked invoice."""
        self.ensure_one()
        if not self.invoice_id:
            raise UserError("No invoice generated yet. Click 'Generate Invoice' first.")
        return self._open_invoice_action()

    # ─────────────────────────────────────────────
    # Stock Validation & Deduction
    # ─────────────────────────────────────────────
    def _validate_and_deduct_stock(self):
        """Check stock availability for all spare parts.
        Raises ValidationError if insufficient.
        Deducts stock via stock.move on success.
        """
        self.ensure_one()
        if not self.spare_part_line_ids:
            return

        # Find the default internal location (Virtual Locations / Customers for dest)
        warehouse = self.env['stock.warehouse'].search([], limit=1)
        if not warehouse:
            raise UserError("No warehouse found. Please configure a warehouse first.")

        src_location = warehouse.lot_stock_id  # Stock location
        dest_location = self.env.ref('stock.stock_location_customers')

        for line in self.spare_part_line_ids:
            product = line.product_id
            qty_on_hand = product.with_context(
                location=src_location.id
            ).qty_available
            if qty_on_hand < line.quantity:
                raise ValidationError(
                    f"Insufficient stock for '{product.name}'.\n"
                    f"Required: {line.quantity}, Available: {qty_on_hand}."
                )

        # All OK — deduct stock
        for line in self.spare_part_line_ids:
            move = self.env['stock.move'].create({
                'name': f"Service Order: {self.name} - {line.product_id.name}",
                'product_id': line.product_id.id,
                'product_uom': line.product_id.uom_id.id,
                'product_uom_qty': line.quantity,
                'location_id': src_location.id,
                'location_dest_id': dest_location.id,
                'origin': self.name,
            })
            move._action_confirm()
            move._action_assign()
            move.move_line_ids.write({'qty_done': line.quantity})
            move._action_done()

    # ─────────────────────────────────────────────
    # Email
    # ─────────────────────────────────────────────
    def _send_delivery_email(self):
        """Send delivery notification email to customer."""
        template = self.env.ref(
            'vehicle_service_management.email_template_vehicle_delivery',
            raise_if_not_found=False,
        )
        if template and self.customer_id.email:
            template.send_mail(self.id, force_send=True)

    # ─────────────────────────────────────────────
    # Overdue Color Helper
    # ─────────────────────────────────────────────
    def _is_overdue(self):
        """Return True if delivery_date is in the past and order not delivered."""
        today = fields.Date.today()
        return (
            self.delivery_date
            and self.delivery_date < today
            and self.state not in ('delivered', 'cancelled')
        )
