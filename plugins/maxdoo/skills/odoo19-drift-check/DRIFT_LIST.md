# Odoo 19 drift list (fields and models that existed in 16/17/18 and are gone or renamed in 19)

Generated from `data/drift.json` (built by `scripts/build_index.py` from the Odoo 19 Community source). Regenerate, do not edit.

## Removed models

- `account.fiscal.position.tax` (was in 18)
- `account.reconcile.model.partner.mapping` (was in 17/18)
- `bus.presence` (was in 16/17/18)
- `google.calendar.credentials` (was in 16/17)
- `hr.attendance.overtime` (was in 16/17/18)
- `hr.attendance.report` (was in 16)
- `hr.candidate` (was in 18)
- `hr.candidate.skill` (was in 18)
- `hr.employee.base` (was in 16/17/18)
- `hr.employee.skill.log` (was in 16/17/18)
- `hr.expense.sheet` (was in 16/17/18)
- `hr.leave.stress.day` (was in 16)
- `hr.plan` (was in 16)
- `hr.plan.activity.type` (was in 16)
- `im_livechat.report.operator` (was in 16/17/18)
- `ir.property` (was in 16/17)
- `mail.channel` (was in 16)
- `mail.channel.member` (was in 16)
- `mail.channel.rtc.session` (was in 16)
- `mail.notification.web.push` (was in 17)
- `mail.partner.device` (was in 17)
- `mail.shortcode` (was in 16/17)
- `mailing.contact.subscription` (was in 16)
- `microsoft.calendar.credentials` (was in 17)
- `mrp.document` (was in 16/17)
- `payment.icon` (was in 16)
- `pos.combo` (was in 17)
- `pos.combo.line` (was in 17)
- `pos_restaurant.pos_config_main_bar` (was in 18)
- `product.packaging` (was in 16/17/18)
- `purchase.requisition.type` (was in 16/17)
- `report.pos_hr.multi_employee_sales_report` (was in 18)
- `report.product.report_producttemplatelabel` (was in 16)
- `report.stock.report_product_product_replenishment` (was in 16)
- `res.partner.autocomplete.sync` (was in 16/17/18)
- `sale.edi.common` (was in 18)
- `sale.order.option` (was in 16/17/18)
- `sale.order.template.option` (was in 16/17/18)
- `sms.api` (was in 16)
- `stock.lot.report` (was in 18)
- `stock.package_level` (was in 16/17/18)
- `stock.valuation.layer` (was in 16/17/18)
- `uom.category` (was in 16/17/18)

## account.account
- `allowed_journal_ids` (was in 17/18)
- `company_id` (was in 17)
- `deprecated` (was in 17/18)

## account.account.tag
- `tax_negate` (was in 17/18)

## account.analytic.line
- `allowed_so_line_ids` (was in 17)
- `ancestor_task_id` (was in 16)
- `plan_id` (was in 16)
- `product_uom_category_id` (was in 16/17/18)
- `stock_task_id` (was in 16)

## account.analytic.plan
- `company_id` (was in 16)

## account.cash.rounding
- `company_id` (was in 17)

## account.full.reconcile
- `exchange_move_id` (was in 17/18)

## account.group
- `parent_path` (was in 17)

## account.journal
- `account_control_ids` (was in 17/18)
- `autocheck_on_post` (was in 18)
- `sale_activity_note` (was in 17)
- `sale_activity_type_id` (was in 17)
- `sale_activity_user_id` (was in 17)
- `secure_sequence_id` (was in 17)

## account.move
- `expense_sheet_id` (was in 16/17/18)
- `made_sequence_hole` (was in 17)
- `partner_credit` (was in 17/18)
- `payment_id` (was in 17)
- `peppol_is_demo_uuid` (was in 17)
- `preferred_payment_method_id` (was in 16/17)
- `repair_ids` (was in 16)
- `reversal_move_id` (was in 17)
- `send_and_print_values` (was in 17)
- `show_commercial_partner_warning` (was in 17/18)
- `stock_move_id` (was in 16/17/18)
- `stock_valuation_layer_ids` (was in 16/17/18)
- `string_to_hash` (was in 17)
- `to_check` (was in 17)

## account.move.line
- `blocked` (was in 17)
- `compute_all_tax` (was in 17)
- `compute_all_tax_dirty` (was in 17)
- `product_uom_category_id` (was in 17/18)
- `repair_fee_ids` (was in 16)
- `repair_line_ids` (was in 16)
- `stock_valuation_layer_ids` (was in 16/17/18)
- `tax_key` (was in 17)
- `tax_tag_invert` (was in 17/18)

## account.move.send
- `account_peppol_edi_mode_info` (was in 17)
- `attachments_not_supported` (was in 17)
- `checkbox_download` (was in 17)
- `checkbox_send_by_post` (was in 17)
- `checkbox_send_mail` (was in 17)
- `checkbox_send_peppol` (was in 17)
- `checkbox_ubl_cii_label` (was in 17)
- `checkbox_ubl_cii_xml` (was in 17)
- `company_id` (was in 17)
- `display_attachments_widget` (was in 17)
- `display_mail_composer` (was in 17)
- `enable_download` (was in 17)
- `enable_peppol` (was in 17)
- `enable_send_by_post` (was in 17)
- `enable_send_mail` (was in 17)
- `enable_ubl_cii_xml` (was in 17)
- `mail_attachments_widget` (was in 17)
- `mail_body` (was in 17)
- `mail_lang` (was in 17)
- `mail_partner_ids` (was in 17)
- `mail_subject` (was in 17)
- `mail_template_id` (was in 17)
- `mode` (was in 17)
- `move_ids` (was in 17)
- `peppol_warning` (was in 17)
- `send_by_post_cost` (was in 17)
- `send_by_post_readonly` (was in 17)
- `send_by_post_warning_message` (was in 17)
- `send_mail_readonly` (was in 17)
- `send_mail_warning_message` (was in 17)
- `show_ubl_company_warning` (was in 17)
- `ubl_partner_warning` (was in 17)

## account.move.send.wizard
- `is_download_only` (was in 18)
- `mail_body` (was in 18)
- `mail_lang` (was in 18)
- `mail_subject` (was in 18)
- `mail_template_id` (was in 18)

## account.payment
- `destination_journal_id` (was in 17)
- `expense_sheet_id` (was in 18)
- `is_internal_transfer` (was in 17)

## account.reconcile.model
- `allow_payment_tolerance` (was in 17/18)
- `auto_reconcile` (was in 17/18)
- `counterpart_type` (was in 18)
- `decimal_separator` (was in 17/18)
- `match_nature` (was in 17/18)
- `match_note` (was in 17/18)
- `match_note_param` (was in 17/18)
- `match_partner` (was in 17/18)
- `match_partner_category_ids` (was in 17/18)
- `match_same_currency` (was in 17/18)
- `match_text_location_label` (was in 17/18)
- `match_text_location_note` (was in 17/18)
- `match_text_location_reference` (was in 17/18)
- `match_transaction_type` (was in 17/18)
- `match_transaction_type_param` (was in 17/18)
- `matching_order` (was in 17/18)
- `number_entries` (was in 17/18)
- `partner_mapping_line_ids` (was in 17/18)
- `past_months_limit` (was in 17/18)
- `payment_tolerance_param` (was in 17/18)
- `payment_tolerance_type` (was in 17/18)
- `rule_type` (was in 17/18)
- `show_decimal_separator` (was in 17/18)
- `to_check` (was in 17/18)

## account.reconcile.model.line
- `allow_payment_tolerance` (was in 17/18)
- `force_tax_included` (was in 17/18)
- `journal_id` (was in 17/18)
- `payment_tolerance_param` (was in 17/18)
- `rule_type` (was in 17/18)
- `show_force_tax_included` (was in 17/18)

## account.report
- `filter_fiscal_position` (was in 17/18)

## account.report.external.value
- `foreign_vat_fiscal_position_id` (was in 17/18)

## account.root
- `company_id` (was in 17)

## account.setup.bank.manual.config
- `num_journals_without_account` (was in 17/18)

## account.tax
- `name_searchable` (was in 17/18)
- `python_applicable` (was in 16/17)
- `python_compute` (was in 16/17)

## account_edi_proxy_client.user
- `edi_format_code` (was in 16)
- `edi_format_id` (was in 16)
- `peppol_verification_code` (was in 17/18)
- `private_key` (was in 16/17)
- `private_key_filename` (was in 16/17)

## analytic.mixin
- `analytic_distribution_search` (was in 16/17)

## applicant.get.refuse.reason
- `applicant_emails` (was in 17/18)
- `single_applicant_email` (was in 18)

## base.automation
- `action_server_id` (was in 16)
- `least_delay_msg` (was in 16/17/18)
- `trg_field_ref_display_name` (was in 17)

## base.module.uninstall
- `module_id` (was in 16/17/18)

## calendar.alarm
- `sms_notify_responsible` (was in 17/18)

## calendar.event
- `attendee_status` (was in 16)
- `candidate_id` (was in 18)

## calendar.popover.delete.wizard
- `record` (was in 17/18)

## chatbot.message
- `mail_channel_id` (was in 16)

## crm.iap.lead.mining.request
- `display_lead_label` (was in 16/17)

## crm.lead
- `calendar_event_count` (was in 16)
- `date_action_last` (was in 16)
- `kanban_state` (was in 16/17)
- `mobile` (was in 16/17/18)
- `title` (was in 16/17/18)

## crm.partner.report.assign
- `team_id` (was in 16/17)

## crm.stage
- `team_id` (was in 16/17/18)

## crm.team
- `alias_user_id` (was in 16)
- `dashboard_graph_data` (was in 16/17/18)
- `opportunities_amount` (was in 16/17/18)
- `opportunities_count` (was in 16/17/18)
- `opportunities_overdue_amount` (was in 16/17/18)
- `opportunities_overdue_count` (was in 16/17/18)
- `pos_order_amount_total` (was in 16/17/18)
- `pos_sessions_open_count` (was in 16/17/18)
- `quotations_amount` (was in 16/17/18)
- `quotations_count` (was in 16/17/18)
- `sales_to_invoice_count` (was in 16/17/18)
- `use_quotations` (was in 16)

## crm.team.member
- `mobile` (was in 16/17/18)

## discuss.channel
- `allow_public_upload` (was in 17/18)
- `anonymous_name` (was in 17/18)
- `is_chat` (was in 17)
- `livechat_active` (was in 17/18)

## discuss.channel.member
- `fold_state` (was in 17/18)
- `is_minimized` (was in 17)

## event.booth
- `contact_mobile` (was in 16)
- `sponsor_mobile` (was in 16/17/18)

## event.booth.registration
- `contact_mobile` (was in 16)
- `sponsor_mobile` (was in 16/17/18)

## event.event
- `auto_confirm` (was in 16)
- `date_begin_located` (was in 16/17/18)
- `date_end_located` (was in 16/17/18)
- `has_lead_request` (was in 18)
- `kanban_state_label` (was in 16/17/18)
- `legend_blocked` (was in 16/17/18)
- `legend_done` (was in 16/17/18)
- `legend_normal` (was in 16/17/18)
- `location_menu` (was in 16/17/18)
- `location_menu_ids` (was in 16/17/18)
- `menu_register_cta` (was in 16/17)
- `sale_price_subtotal` (was in 16/17/18)
- `seats_expected` (was in 16)
- `seats_unconfirmed` (was in 16)

## event.event.ticket
- `seats_unconfirmed` (was in 16)

## event.mail
- `template_model_id` (was in 16/17)

## event.question
- `event_id` (was in 17/18)
- `event_type_id` (was in 17/18)

## event.registration
- `is_paid` (was in 16)
- `mobile` (was in 16)
- `payment_status` (was in 16)

## event.sale.report
- `is_paid` (was in 16)
- `payment_status` (was in 16)

## event.sponsor
- `chat_room_id` (was in 16/17/18)
- `mobile` (was in 16/17/18)
- `partner_mobile` (was in 16/17/18)
- `room_name` (was in 16/17/18)

## event.stage
- `legend_blocked` (was in 16/17/18)
- `legend_done` (was in 16/17/18)
- `legend_normal` (was in 16/17/18)

## event.type
- `auto_confirm` (was in 16)
- `menu_register_cta` (was in 16/17)

## event.type.mail
- `template_model_id` (was in 16/17)

## fleet.vehicle
- `contract_renewal_name` (was in 16/17)
- `contract_renewal_total` (was in 16/17)
- `first_contract_date` (was in 16/17/18)

## forum.forum
- `allow_bump` (was in 16)
- `menu_id` (was in 16/17)
- `teaser` (was in 16/17/18)

## forum.post
- `bump_date` (was in 16)

## google.gmail.mixin
- `google_gmail_authorization_code` (was in 16/17/18)

## homework.location.wizard
- `user_can_edit` (was in 18)

## hr.applicant
- `candidate_id` (was in 18)
- `candidate_skill_ids` (was in 18)
- `description` (was in 16/17)
- `emp_id` (was in 16/17)
- `is_interviewer` (was in 16/17)
- `name` (was in 16/17)
- `other_applications_count` (was in 18)
- `partner_mobile` (was in 16/17)
- `partner_mobile_sanitized` (was in 17)
- `response_id` (was in 16)
- `response_state` (was in 16)

## hr.attendance
- `in_city` (was in 17/18)
- `in_country_name` (was in 17/18)
- `no_validated_overtime_hours` (was in 18)
- `out_city` (was in 17/18)
- `out_country_name` (was in 17/18)

## hr.department
- `expense_sheets_to_approve_count` (was in 16/17/18)

## hr.departure.reason
- `reason_code` (was in 17/18)

## hr.departure.wizard
- `archive_allocation` (was in 16/17)
- `archive_private_address` (was in 16)
- `cancel_leaves` (was in 16/17)
- `employee_id` (was in 16/17/18)

## hr.employee
- `address_home_id` (was in 16)
- `applicant_id` (was in 16/17)
- `bank_account_id` (was in 16/17/18)
- `candidate_id` (was in 18)
- `gender` (was in 16/17/18)
- `is_address_home_a_company` (was in 16)
- `newly_hired_employee` (was in 16)
- `notes` (was in 16/17/18)
- `sinid` (was in 16/17/18)

## hr.employee.public
- `employee_type` (was in 16)
- `related_contact_ids` (was in 16)

## hr.expense
- `accounting_date` (was in 16/17/18)
- `amount_tax` (was in 16)
- `amount_tax_company` (was in 16)
- `approved_by` (was in 16/17/18)
- `approved_on` (was in 16/17/18)
- `attachment_number` (was in 16)
- `is_ref_editable` (was in 16)
- `is_refused` (was in 16)
- `label_convert_rate` (was in 16)
- `product_uom_category_id` (was in 16/17/18)
- `reference` (was in 16)
- `same_currency` (was in 16)
- `sample` (was in 16)
- `sheet_id` (was in 16/17/18)
- `sheet_is_editable` (was in 16)
- `total_amount_company` (was in 16)
- `unit_amount` (was in 16)
- `unit_amount_display` (was in 16)

## hr.expense.approve.duplicate
- `sheet_ids` (was in 16/17/18)

## hr.expense.refuse.wizard
- `hr_expense_ids` (was in 16)
- `hr_expense_sheet_id` (was in 16)
- `sheet_ids` (was in 17/18)

## hr.expense.split
- `amount_tax` (was in 16)
- `total_amount` (was in 16)

## hr.expense.split.wizard
- `total_amount` (was in 16)
- `total_amount_original` (was in 16)
- `total_amount_taxes` (was in 16)

## hr.job
- `activities_overdue` (was in 16/17/18)
- `activities_today` (was in 16/17/18)
- `date_from` (was in 18)
- `date_to` (was in 18)
- `hr_responsible_id` (was in 16)

## hr.leave
- `active` (was in 16/17)
- `all_employee_ids` (was in 16/17)
- `can_reset` (was in 16/17/18)
- `category_id` (was in 16/17)
- `employee_ids` (was in 16/17)
- `has_stress_day` (was in 16)
- `holiday_allocation_id` (was in 16)
- `holiday_type` (was in 16/17)
- `is_user_only_responsible` (was in 17)
- `linked_request_ids` (was in 16/17)
- `manager_id` (was in 16/17/18)
- `mode_company_id` (was in 16/17)
- `multi_employee` (was in 16/17)
- `number_of_days_display` (was in 16/17)
- `number_of_hours_display` (was in 16/17)
- `number_of_hours_text` (was in 16/17)
- `overtime_id` (was in 16/17/18)
- `parent_id` (was in 16/17)
- `report_note` (was in 16/17)

## hr.leave.accrual.level
- `first_day_display` (was in 16/17/18)
- `first_month_day_display` (was in 16/17/18)
- `frequency_hourly_source` (was in 17/18)
- `is_based_on_worked_time` (was in 16)
- `parent_id` (was in 16)
- `second_day_display` (was in 16/17/18)
- `second_month_day_display` (was in 16/17/18)
- `yearly_day_display` (was in 16/17/18)

## hr.leave.accrual.plan
- `carryover_day_display` (was in 17/18)

## hr.leave.allocation
- `active` (was in 16/17)
- `can_reset` (was in 16)
- `category_id` (was in 16/17)
- `employee_ids` (was in 16/17)
- `has_accrual_plan` (was in 17)
- `holiday_type` (was in 16/17)
- `hr_attendance_overtime` (was in 16/17)
- `linked_request_ids` (was in 16/17)
- `mode_company_id` (was in 16/17)
- `multi_employee` (was in 16/17)
- `overtime_id` (was in 16/17/18)
- `parent_id` (was in 16/17)
- `private_name` (was in 16/17)
- `taken_leave_ids` (was in 16)

## hr.leave.report
- `active` (was in 16)
- `active_employee` (was in 16)
- `category_id` (was in 16/17)
- `holiday_type` (was in 16/17)

## hr.leave.type
- `closest_allocation_to_expire` (was in 16)
- `color_name` (was in 16)
- `hr_attendance_overtime` (was in 16/17)
- `remaining_leaves` (was in 16)
- `responsible_id` (was in 16)
- `show_on_dashboard` (was in 18)
- `timesheet_generate` (was in 16/17/18)
- `timesheet_project_id` (was in 16/17/18)
- `timesheet_task_id` (was in 16/17/18)
- `virtual_leaves_taken` (was in 16)

## hr.resume.line
- `display_type` (was in 16/17/18)

## hr.timesheet.attendance.report
- `user_id` (was in 16)

## hr.work.entry
- `date_start` (was in 16/17/18)
- `date_stop` (was in 16/17/18)

## iap.account
- `account_info_id` (was in 17)
- `account_info_ids` (was in 17)
- `show_token` (was in 17)
- `warn_me` (was in 17)
- `warning_email` (was in 17)

## im_livechat.channel
- `image_128` (was in 16/17/18)
- `input_placeholder` (was in 16/17/18)
- `website_description` (was in 16/17/18)

## im_livechat.channel.rule
- `chatbot_only_if_no_operator` (was in 16/17/18)

## im_livechat.report.channel
- `days_of_activity` (was in 16/17/18)
- `is_anonymous` (was in 16/17/18)
- `is_happy` (was in 16/17/18)
- `is_unrated` (was in 16/17/18)
- `is_without_answer` (was in 16/17/18)
- `nbr_speaker` (was in 16/17/18)
- `technical_name` (was in 16/17/18)

## ir.actions.act_window
- `groups_id` (was in 16/17/18)
- `search_view` (was in 16)

## ir.actions.report
- `groups_id` (was in 16/17/18)

## ir.actions.server
- `fields_lines` (was in 16)
- `groups_id` (was in 16/17/18)

## ir.cron
- `doall` (was in 16/17)
- `numbercall` (was in 16/17)

## ir.filters
- `user_id` (was in 16/17/18)

## ir.model.fields
- `complete_name` (was in 16/17/18)

## ir.module.category
- `module_nr` (was in 16)

## ir.ui.menu
- `groups_id` (was in 16/17/18)

## ir.ui.view
- `field_parent` (was in 16)
- `groups_id` (was in 16/17/18)

## lot.label.layout
- `picking_ids` (was in 16)

## loyalty.reward
- `tax_ids` (was in 18)

## mail.activity.plan
- `assignation_summary` (was in 17)

## mail.activity.schedule
- `plan_assignation_summary` (was in 17)
- `plan_date_deadline` (was in 17)
- `plan_summary` (was in 18)

## mail.activity.type
- `keep_done` (was in 17/18)

## mail.alias
- `alias_user_id` (was in 16)

## mail.canned.response
- `description` (was in 18)

## mail.compose.message
- `active_domain` (was in 16)
- `auto_delete_message` (was in 16)
- `is_log` (was in 16)
- `notify` (was in 16)
- `record_name` (was in 16/17/18)
- `res_id` (was in 16)
- `use_active_domain` (was in 16)

## mail.group
- `alias_fullname` (was in 16)

## mail.link.preview
- `is_hidden` (was in 18)
- `message_id` (was in 16/17/18)

## mail.mail
- `to_delete` (was in 16)

## mail.message
- `account_audit_log_activated` (was in 18)
- `canned_response_ids` (was in 16)
- `description` (was in 16/17)
- `link_preview_ids` (was in 16/17/18)
- `parent_author_name` (was in 17/18)
- `parent_body` (was in 17/18)

## mail.template
- `report_name` (was in 16)
- `report_template` (was in 16)

## mail.thread
- `message_main_attachment_id` (was in 16)

## mail.thread.phone
- `mobile_blacklisted` (was in 16/17/18)

## mail.tracking.value
- `field` (was in 16)
- `field_desc` (was in 16)
- `field_groups` (was in 16/17)
- `field_type` (was in 16)
- `new_value_monetary` (was in 16)
- `old_value_monetary` (was in 16)
- `tracking_sequence` (was in 16)

## mailing.contact
- `subscription_list_ids` (was in 16)
- `title_id` (was in 16/17/18)

## mailing.trace
- `sms_sms_id` (was in 16)
- `sms_sms_id_int` (was in 16)

## maintenance.equipment
- `location` (was in 16/17/18)
- `maintenance_duration` (was in 16)
- `next_action_date` (was in 16)
- `period` (was in 16)

## maintenance.equipment.category
- `alias_id` (was in 16/17/18)

## microsoft.calendar.sync
- `ms_organizer_event_id` (was in 16/17)

## microsoft.outlook.mixin
- `is_microsoft_outlook_configured` (was in 16/17/18)

## mrp.bom
- `analytic_account_id` (was in 16)
- `analytic_account_ids` (was in 17)
- `analytic_distribution` (was in 17)
- `analytic_distribution_text` (was in 17)
- `product_uom_category_id` (was in 16/17/18)

## mrp.bom.byproduct
- `product_uom_category_id` (was in 16/17/18)

## mrp.bom.line
- `manual_consumption` (was in 16/17/18)
- `manual_consumption_readonly` (was in 16/17)
- `product_uom_category_id` (was in 16/17/18)

## mrp.production
- `analytic_account_id` (was in 16)
- `analytic_account_ids` (was in 17)
- `confirm_cancel` (was in 16/17)
- `date_planned_finished` (was in 16)
- `date_planned_start` (was in 16)
- `lot_producing_id` (was in 16/17/18)
- `procurement_group_id` (was in 16/17/18)
- `product_uom_category_id` (was in 16/17/18)
- `production_duration_expected` (was in 16)
- `production_real_duration` (was in 16)
- `show_serial_mass_produce` (was in 16/17)
- `use_auto_consume_components_lots` (was in 16/17)

## mrp.production.split
- `counter` (was in 16/17/18)

## mrp.routing.workcenter
- `note` (was in 16/17/18)
- `worksheet` (was in 16/17/18)
- `worksheet_google_slide` (was in 16/17/18)
- `worksheet_type` (was in 16/17/18)

## mrp.workcenter
- `costs_hour_account_id` (was in 16)
- `default_capacity` (was in 16/17/18)
- `workorder_pending_count` (was in 16/17/18)

## mrp.workcenter.productivity
- `cost_already_recorded` (was in 16)

## mrp.workorder
- `date_planned_finished` (was in 16)
- `date_planned_start` (was in 16)
- `finished_lot_id` (was in 16/17/18)
- `has_worksheet` (was in 17/18)
- `mo_analytic_account_line_id` (was in 16)
- `operation_note` (was in 16/17/18)
- `wc_analytic_account_line_id` (was in 16)
- `worksheet` (was in 16/17/18)
- `worksheet_google_slide` (was in 16/17/18)
- `worksheet_type` (was in 16/17/18)

## onboarding.onboarding
- `panel_background_color` (was in 16)
- `panel_background_image` (was in 16)

## onboarding.onboarding.step
- `onboarding_id` (was in 16)

## onboarding.progress.step
- `onboarding_id` (was in 16)
- `progress_id` (was in 16)

## payment.link.wizard
- `available_provider_ids` (was in 16)
- `description` (was in 16)
- `has_multiple_providers` (was in 16)
- `payment_provider_selection` (was in 16)

## payment.provider
- `adyen_checkout_api_url` (was in 16)
- `adyen_recurring_api_url` (was in 16)
- `asiapay_currency_id` (was in 16)
- `authorize_currency_id` (was in 16)
- `authorize_payment_method_type` (was in 16)
- `display_as` (was in 16)
- `fees_active` (was in 16)
- `fees_dom_fixed` (was in 16)
- `fees_dom_var` (was in 16)
- `fees_int_fixed` (was in 16)
- `fees_int_var` (was in 16)
- `payment_icon_ids` (was in 16)
- `paypal_pdt_token` (was in 16/17)
- `paypal_seller_account` (was in 16)
- `paypal_use_ipn` (was in 16)
- `redsys_currency` (was in 17/18)
- `redsys_merchant_data` (was in 17/18)
- `redsys_merchant_description` (was in 17/18)
- `redsys_merchant_lang` (was in 17/18)
- `redsys_merchant_name` (was in 17/18)
- `redsys_pay_method` (was in 17/18)
- `redsys_signature_version` (was in 17/18)
- `redsys_terminal` (was in 17/18)
- `redsys_transaction_type` (was in 17/18)
- `require_currency` (was in 17)
- `show_allow_express_checkout` (was in 16/17)
- `show_allow_tokenization` (was in 16/17)
- `show_auth_msg` (was in 16/17)
- `show_cancel_msg` (was in 16/17)
- `show_credentials_page` (was in 16/17)
- `show_done_msg` (was in 16/17)
- `show_payment_icon_ids` (was in 16)
- `show_pending_msg` (was in 16/17)
- `show_pre_msg` (was in 16/17)
- `support_fees` (was in 16)

## payment.token
- `authorize_payment_method_type` (was in 16)
- `verified` (was in 16)

## payment.transaction
- `callback_hash` (was in 16/17)
- `callback_is_done` (was in 16/17)
- `callback_method` (was in 16/17)
- `callback_model_id` (was in 16/17)
- `callback_res_id` (was in 16/17)
- `fees` (was in 16)
- `redsys_txnid` (was in 17/18)
- `stripe_payment_intent` (was in 16)

## peppol.registration
- `account_peppol_migration_key` (was in 18)
- `edi_mode_constraint` (was in 18)
- `verification_code` (was in 18)

## pos.bill
- `for_all_config` (was in 18)

## pos.category
- `child_id` (was in 16/17)

## pos.config
- `customer_display_type` (was in 18)
- `employee_ids` (was in 16)
- `gift_card_settings` (was in 16/17)
- `iface_customer_facing_display` (was in 16/17)
- `iface_customer_facing_display_background_image_1920` (was in 17)
- `iface_customer_facing_display_local` (was in 16/17)
- `iface_customer_facing_display_via_proxy` (was in 16/17)
- `iface_orderline_notes` (was in 16/17)
- `iface_start_categ_id` (was in 16/17)
- `is_table_management` (was in 16)
- `limited_partners_amount` (was in 16)
- `limited_partners_loading` (was in 16)
- `limited_products_amount` (was in 16)
- `limited_products_loading` (was in 16)
- `module_pos_mercury` (was in 16/17)
- `module_pos_restaurant_appointment` (was in 17/18)
- `number_of_opened_session` (was in 16)
- `orderlines_sequence_in_cart_by_category` (was in 18)
- `partner_load_background` (was in 16)
- `product_load_background` (was in 16)
- `self_ordering_alternative_fp_id` (was in 17)
- `self_ordering_takeaway` (was in 17/18)
- `sequence_id` (was in 16/17/18)
- `sequence_line_id` (was in 16/17/18)
- `start_category` (was in 16/17)
- `takeaway` (was in 18)
- `takeaway_fp_id` (was in 18)

## pos.order
- `general_note` (was in 18)
- `is_refunded` (was in 16/17)
- `multiprint_resume` (was in 16)
- `note` (was in 16/17)
- `procurement_group_id` (was in 16/17/18)
- `refunded_order_ids` (was in 16/17)
- `refunded_orders_count` (was in 16/17)
- `take_away` (was in 17)
- `takeaway` (was in 18)
- `to_ship` (was in 16)

## pos.order.line
- `mp_skip` (was in 16)
- `skip_change` (was in 17/18)

## pos.payment
- `razorpay_authcode` (was in 17)
- `razorpay_card_owner_name` (was in 17)
- `razorpay_card_scheme` (was in 17)
- `razorpay_issuer_bank` (was in 17)
- `razorpay_issuer_card_no` (was in 17)
- `razorpay_payment_method` (was in 17)
- `razorpay_reference_no` (was in 17)

## pos.payment.method
- `adyen_latest_diagnosis` (was in 16/17)

## pos.session
- `cash_register_total_entry_encoding` (was in 16/17)
- `login_number` (was in 16/17/18)
- `sequence_number` (was in 16/17/18)

## product.category
- `property_account_creditor_price_difference_categ` (was in 17/18)
- `property_account_downpayment_categ_id` (was in 18)
- `property_stock_account_input_categ_id` (was in 16/17/18)
- `property_stock_account_output_categ_id` (was in 16/17/18)

## product.document
- `attached_on` (was in 17)

## product.label.layout
- `move_line_ids` (was in 16)
- `picking_quantity` (was in 16)

## product.pricelist
- `discount_policy` (was in 16/17)

## product.pricelist.item
- `active` (was in 16)
- `product_uom` (was in 18)

## product.product
- `packaging_ids` (was in 16/17/18)
- `pricelist_item_count` (was in 16/17/18)
- `quantity_svl` (was in 16/17/18)
- `ribbon_id` (was in 17)
- `stock_valuation_layer_ids` (was in 16/17/18)
- `value_svl` (was in 16/17/18)

## product.replenish
- `product_uom_category_id` (was in 16/17/18)
- `route_ids` (was in 16)

## product.ribbon
- `html` (was in 16/17)
- `html_class` (was in 16/17)
- `product_tag_ids` (was in 16)

## product.supplierinfo
- `product_uom` (was in 16/17/18)

## product.tag
- `ribbon_id` (was in 16)
- `visible_on_ecommerce` (was in 17/18)

## product.template
- `create_repair` (was in 17/18)
- `days_to_prepare_mo` (was in 16)
- `description_self_order` (was in 17)
- `detailed_type` (was in 16/17)
- `packaging_ids` (was in 16/17/18)
- `pos_categ_id` (was in 16)
- `pricelist_item_count` (was in 16/17/18)
- `priority` (was in 16/17)
- `produce_delay` (was in 16)
- `property_account_creditor_price_difference` (was in 17/18)
- `purchase_line_warn` (was in 16/17/18)
- `sale_line_warn` (was in 16/17/18)
- `uom_category_id` (was in 18)
- `uom_po_id` (was in 16/17/18)
- `visible_qty_configurator` (was in 16)

## project.milestone
- `product_uom` (was in 17/18)
- `sale_line_name` (was in 16)

## project.project
- `alias_enabled` (was in 16)
- `alias_value` (was in 16)
- `allow_rating` (was in 16/17)
- `allow_subtasks` (was in 16)
- `analytic_account_id` (was in 16/17)
- `billable_percentage` (was in 16/17)
- `commercial_partner_id` (was in 16)
- `display_create_order` (was in 16)
- `doc_count` (was in 16/17)
- `expenses_count` (was in 16/17)
- `location_dest_id` (was in 16)
- `location_id` (was in 16)
- `partner_email` (was in 16)
- `partner_phone` (was in 16)
- `picking_type_id` (was in 16)
- `rating_active` (was in 16/17/18)
- `rating_request_deadline` (was in 16/17/18)
- `rating_status` (was in 16/17/18)
- `rating_status_period` (was in 16/17/18)
- `stock_analytic_date` (was in 16)
- `task_count_with_subtasks` (was in 16)
- `timesheet_count` (was in 16)
- `workorder_count` (was in 16/17)

## project.share.wizard
- `access_mode` (was in 16/17)
- `display_access_mode` (was in 16/17)

## project.task
- `allow_moves_action_assign` (was in 16)
- `allow_moves_action_confirm` (was in 16)
- `allow_subtasks` (was in 16)
- `analytic_account_id` (was in 16/17)
- `ancestor_id` (was in 16)
- `child_text` (was in 16)
- `commercial_partner_id` (was in 16)
- `display_project_id` (was in 16)
- `done_stock_moves` (was in 16)
- `fri` (was in 16)
- `group_id` (was in 16)
- `is_analytic_account_id_changed` (was in 16)
- `is_blocked` (was in 16)
- `is_private` (was in 16)
- `kanban_state` (was in 16)
- `kanban_state_label` (was in 16)
- `legend_blocked` (was in 16)
- `legend_done` (was in 16)
- `legend_normal` (was in 16)
- `location_dest_id` (was in 16)
- `location_id` (was in 16)
- `manager_id` (was in 16)
- `mon` (was in 16)
- `move_ids` (was in 16)
- `partner_city` (was in 16)
- `partner_email` (was in 16)
- `partner_is_company` (was in 16)
- `picking_type_id` (was in 16)
- `planned_hours` (was in 16)
- `project_analytic_account_id` (was in 16)
- `project_color` (was in 16)
- `recurrence_message` (was in 16)
- `recurrence_update` (was in 16)
- `repeat_day` (was in 16)
- `repeat_month` (was in 16)
- `repeat_number` (was in 16)
- `repeat_on_month` (was in 16)
- `repeat_on_year` (was in 16)
- `repeat_show_day` (was in 16)
- `repeat_show_dow` (was in 16)
- `repeat_show_month` (was in 16)
- `repeat_show_week` (was in 16)
- `repeat_week` (was in 16)
- `repeat_weekday` (was in 16)
- `sat` (was in 16)
- `scrap_count` (was in 16)
- `scrap_ids` (was in 16)
- `show_display_in_project` (was in 18)
- `so_analytic_account_id` (was in 16/17)
- `stock_analytic_account_id` (was in 16)
- `stock_analytic_date` (was in 16)
- `stock_analytic_distribution` (was in 16)
- `stock_analytic_line_ids` (was in 16)
- `stock_moves_is_locked` (was in 16)
- `stock_state` (was in 16)
- `subtask_planned_hours` (was in 16)
- `sun` (was in 16)
- `thu` (was in 16)
- `tue` (was in 16)
- `unreserve_visible` (was in 16)
- `use_stock_moves` (was in 16)
- `wed` (was in 16)

## project.task.burndown.chart.report
- `display_project_id` (was in 16)
- `has_late_and_unreached_milestone` (was in 16)
- `planned_hours` (was in 16)

## project.task.recurrence
- `fri` (was in 16)
- `mon` (was in 16)
- `next_recurrence_date` (was in 16)
- `recurrence_left` (was in 16)
- `repeat_day` (was in 16)
- `repeat_month` (was in 16)
- `repeat_number` (was in 16)
- `repeat_on_month` (was in 16)
- `repeat_on_year` (was in 16)
- `repeat_week` (was in 16)
- `repeat_weekday` (was in 16)
- `sat` (was in 16)
- `sun` (was in 16)
- `thu` (was in 16)
- `tue` (was in 16)
- `wed` (was in 16)

## project.task.type
- `auto_validation_kanban_state` (was in 16)
- `description` (was in 16/17)
- `disabled_rating_warning` (was in 16/17/18)
- `done_stock_moves` (was in 16)
- `legend_blocked` (was in 16)
- `legend_done` (was in 16)
- `legend_normal` (was in 16)
- `use_stock_moves` (was in 16)

## purchase.order
- `group_id` (was in 16/17/18)
- `has_alternatives` (was in 16/17/18)
- `is_quantity_copy` (was in 16/17)
- `mail_reception_confirmed` (was in 16/17/18)
- `mail_reception_declined` (was in 18)
- `mail_reminder_confirmed` (was in 16/17/18)
- `notes` (was in 16/17/18)

## purchase.order.line
- `group_id` (was in 18)
- `product_packaging_id` (was in 16/17/18)
- `product_packaging_qty` (was in 16/17/18)
- `product_uom` (was in 16/17/18)
- `product_uom_category_id` (was in 16/17/18)
- `taxes_id` (was in 16/17/18)

## purchase.report
- `avg_days_to_purchase` (was in 16)
- `avg_receipt_delay` (was in 16)
- `product_uom` (was in 16/17/18)

## purchase.requisition
- `is_quantity_copy` (was in 16/17)
- `ordering_date` (was in 16/17)
- `origin` (was in 16/17)
- `schedule_date` (was in 16/17)
- `state_blanket_order` (was in 16/17)
- `type_id` (was in 16/17)

## purchase.requisition.alternative.warning
- `alternative_po_count` (was in 16)

## purchase.requisition.create.alternative
- `creation_blocked` (was in 16/17/18)
- `partner_id` (was in 16/17/18)

## purchase.requisition.line
- `product_uom_category_id` (was in 16/17/18)
- `schedule_date` (was in 16/17)

## registration.editor
- `seats_available_insufficient` (was in 16)

## registration.editor.line
- `mobile` (was in 16)

## repair.order
- `address_id` (was in 16)
- `allowed_picking_type_ids` (was in 16)
- `amount_tax` (was in 16)
- `amount_total` (was in 16)
- `amount_untaxed` (was in 16)
- `currency_id` (was in 16)
- `default_address_id` (was in 16)
- `description` (was in 16)
- `fees_lines` (was in 16)
- `guarantee_limit` (was in 16)
- `invoice_id` (was in 16)
- `invoice_method` (was in 16)
- `invoice_state` (was in 16)
- `invoiced` (was in 16)
- `is_returned` (was in 16/17/18)
- `operations` (was in 16)
- `partner_invoice_id` (was in 16)
- `pricelist_id` (was in 16)
- `procurement_group_id` (was in 17/18)
- `product_uom_category_id` (was in 16/17/18)
- `quotation_notes` (was in 16)
- `repaired` (was in 16)
- `show_clear_qty_button` (was in 17)
- `show_set_qty_button` (was in 17)

## report.project.task.user
- `active` (was in 16/17/18)
- `ancestor_id` (was in 16)
- `hours_effective` (was in 16)
- `hours_planned` (was in 16)
- `milestone_deadline` (was in 16)
- `milestone_reached` (was in 16)
- `rating_last_text` (was in 16)
- `subtask_effective_hours` (was in 18)
- `total_hours_spent` (was in 17/18)

## res.company
- `account_journal_payment_credit_account_id` (was in 17)
- `account_journal_payment_debit_account_id` (was in 17)
- `alias_domain_name` (was in 17/18)
- `analytic_plan_id` (was in 16)
- `base_onboarding_company_state` (was in 16)
- `candidate_properties_definition` (was in 18)
- `check_account_audit_trail` (was in 18)
- `company_expense_journal_id` (was in 16)
- `expense_outstanding_account_id` (was in 18)
- `expense_product_id` (was in 17)
- `favicon` (was in 16)
- `hr_attendance_overtime` (was in 16/17)
- `invoice_is_download` (was in 17)
- `invoice_is_email` (was in 17)
- `invoice_is_snailmail` (was in 16/17)
- `invoice_is_ubl_cii` (was in 17)
- `is_account_peppol_participant` (was in 17)
- `l10n_br_cpf_code` (was in 16/17/18)
- `manufacturing_lead` (was in 16/17/18)
- `max_tax_lock_date` (was in 17)
- `mobile` (was in 16/17/18)
- `overtime_start_date` (was in 16/17)
- `partner_gid` (was in 16/17/18)
- `payment_onboarding_payment_method` (was in 16/17/18)
- `payment_provider_onboarding_state` (was in 16)
- `period_lock_date` (was in 17)
- `po_lead` (was in 16/17/18)
- `sale_down_payment_product_id` (was in 17)
- `sale_footer` (was in 17)
- `sale_footer_name` (was in 17)
- `sale_header` (was in 17)
- `sale_header_name` (was in 17)
- `sale_onboarding_order_confirmation_state` (was in 16)
- `sale_onboarding_sample_quotation_state` (was in 16)
- `sale_quotation_onboarding_state` (was in 16)
- `stock_move_sms_validation` (was in 16/17/18)
- `website_sale_onboarding_payment_provider_state` (was in 16)

## res.config.settings
- `account_journal_payment_credit_account_id` (was in 17)
- `account_journal_payment_debit_account_id` (was in 17)
- `account_peppol_endpoint_warning` (was in 17)
- `account_peppol_mode_constraint` (was in 17)
- `account_peppol_verification_code` (was in 17)
- `alias_domain` (was in 16)
- `allow_out_of_stock_order` (was in 16/17/18)
- `analytic_plan_id` (was in 16/17)
- `available_threshold` (was in 16/17/18)
- `check_account_audit_trail` (was in 18)
- `company_expense_journal_id` (was in 16)
- `default_purchase_method` (was in 16/17/18)
- `deposit_default_product_id` (was in 16/17)
- `enabled_buy_now_button` (was in 16/17/18)
- `enabled_extra_checkout_step` (was in 16/17/18)
- `expense_alias_prefix` (was in 16)
- `expense_outstanding_account_id` (was in 18)
- `expense_product_id` (was in 17)
- `first_provider_label` (was in 16/17/18)
- `group_applicant_cv_display` (was in 16/17/18)
- `group_attendance_use_pin` (was in 16)
- `group_delivery_invoice_address` (was in 16/17/18)
- `group_display_incoterm` (was in 16)
- `group_project_milestone` (was in 16/17/18)
- `group_project_rating` (was in 16/17/18)
- `group_project_recurring_tasks` (was in 16/17/18)
- `group_project_task_dependencies` (was in 16/17/18)
- `group_sale_pricelist` (was in 16/17)
- `group_show_purchase_receipts` (was in 17/18)
- `group_show_sale_receipts` (was in 17/18)
- `group_stock_accounting_automatic` (was in 17/18)
- `group_stock_packaging` (was in 16/17/18)
- `group_stock_picking_wave` (was in 16/17)
- `group_stock_storage_categories` (was in 16/17)
- `group_subtask_project` (was in 16)
- `group_warning_account` (was in 17/18)
- `hr_attendance_overtime` (was in 16/17)
- `hr_employee_self_edit` (was in 16/17/18)
- `invoice_is_download` (was in 17)
- `invoice_is_email` (was in 17)
- `invoice_is_snailmail` (was in 16/17)
- `invoice_is_ubl_cii` (was in 17)
- `is_account_peppol_participant` (was in 17)
- `is_default_pricelist_displayed` (was in 16)
- `is_stripe_supported_country` (was in 16/17/18)
- `manufacturing_lead` (was in 16/17/18)
- `module_account` (was in 16/17/18)
- `module_account_avatax` (was in 17)
- `module_account_bank_statement_import_camt` (was in 17/18)
- `module_account_bank_statement_import_csv` (was in 17/18)
- `module_account_bank_statement_import_ofx` (was in 17/18)
- `module_account_sepa` (was in 17)
- `module_account_taxcloud` (was in 17)
- `module_base_gengo` (was in 16)
- `module_delivery_fedex` (was in 16/17/18)
- `module_delivery_mondialrelay` (was in 16/17/18)
- `module_delivery_ups` (was in 16/17/18)
- `module_delivery_usps` (was in 16/17/18)
- `module_event_barcode` (was in 16)
- `module_hr_homeworking` (was in 16/17/18)
- `module_l10n_eu_oss` (was in 17/18)
- `module_l10n_mx_edi` (was in 16/17)
- `module_marketing_automation` (was in 16/17/18)
- `module_mrp_workorder` (was in 16)
- `module_payment_paypal` (was in 16)
- `module_pos_mercury` (was in 16/17)
- `module_pos_paytm` (was in 17/18)
- `module_pos_preparation_display` (was in 17/18)
- `module_pos_six` (was in 16/17/18)
- `module_pos_viva_wallet` (was in 18)
- `module_product_images` (was in 16/17/18)
- `module_project_forecast` (was in 16)
- `module_project_timesheet_synchro` (was in 16)
- `module_sale_quotation_builder` (was in 16)
- `module_website_event_meet` (was in 16/17/18)
- `module_website_event_questions` (was in 16)
- `module_website_sale_comparison` (was in 16/17/18)
- `module_website_sale_delivery` (was in 16)
- `module_website_sale_digital` (was in 16)
- `module_website_sale_picking` (was in 16/17)
- `module_website_sale_wishlist` (was in 16/17/18)
- `overtime_start_date` (was in 16/17)
- `po_lead` (was in 16/17/18)
- `pos_customer_display_type` (was in 18)
- `pos_employee_ids` (was in 16)
- `pos_gift_card_settings` (was in 16/17)
- `pos_iface_customer_facing_display_background_image_1920` (was in 17)
- `pos_iface_customer_facing_display_local` (was in 16/17)
- `pos_iface_customer_facing_display_via_proxy` (was in 16/17)
- `pos_iface_orderline_notes` (was in 16/17)
- `pos_iface_start_categ_id` (was in 16/17)
- `pos_is_table_management` (was in 16)
- `pos_limited_partners_amount` (was in 16)
- `pos_limited_partners_loading` (was in 16)
- `pos_limited_products_amount` (was in 16)
- `pos_limited_products_loading` (was in 16)
- `pos_module_pos_restaurant_appointment` (was in 17/18)
- `pos_orderlines_sequence_in_cart_by_category` (was in 18)
- `pos_partner_load_background` (was in 16)
- `pos_product_load_background` (was in 16)
- `pos_self_ordering_alternative_fp_id` (was in 17)
- `pos_self_ordering_takeaway` (was in 17/18)
- `pos_sequence_id` (was in 16/17/18)
- `pos_start_category` (was in 16/17)
- `primary_color` (was in 16)
- `product_pricelist_setting` (was in 16/17)
- `providers_state` (was in 16/17/18)
- `reminder_manager_allow` (was in 16)
- `sale_delivery_settings` (was in 16)
- `sale_footer` (was in 17)
- `sale_footer_name` (was in 17)
- `sale_header` (was in 17)
- `sale_header_name` (was in 17)
- `secondary_color` (was in 16)
- `show_availability` (was in 16/17/18)
- `stock_move_sms_validation` (was in 16/17/18)
- `tenor_content_filter` (was in 17/18)
- `tenor_gif_limit` (was in 17/18)
- `terms_url` (was in 16)
- `timesheet_encode_uom_id` (was in 16)
- `use_mailgateway` (was in 16)
- `use_manufacturing_lead` (was in 16/17/18)
- `use_po_lead` (was in 16/17/18)
- `use_quotation_validity_days` (was in 16)
- `user_default_rights` (was in 16/17/18)
- `website_sale_enabled_portal_reorder_button` (was in 16/17/18)

## res.groups
- `category_id` (was in 16/17/18)
- `color` (was in 16/17/18)
- `trans_implied_ids` (was in 16/17/18)
- `users` (was in 16/17/18)

## res.lang
- `short_time_format` (was in 18)

## res.partner
- `account_peppol_is_endpoint_valid` (was in 17)
- `account_peppol_validity_last_check` (was in 17)
- `account_peppol_verification_label` (was in 17)
- `additional_info` (was in 16/17/18)
- `bank_ids` (was in 16/17)
- `category_id` (was in 16/17)
- `child_ids` (was in 16/17)
- `commercial_partner_id` (was in 16/17)
- `company_id` (was in 16/17)
- `debit_limit` (was in 17/18)
- `duplicated_bank_account_partners_count` (was in 17/18)
- `has_unreconciled_entries` (was in 17)
- `hide_peppol_fields` (was in 17)
- `industry_id` (was in 16/17)
- `invoice_warn` (was in 17/18)
- `invoice_warn_msg` (was in 17/18)
- `is_coa_installed` (was in 17/18)
- `journal_item_count` (was in 17/18)
- `l10n_br_cpf_code` (was in 16)
- `last_time_entries_checked` (was in 17)
- `last_website_so_id` (was in 16/17/18)
- `mobile` (was in 16/17/18)
- `partner_gid` (was in 16/17/18)
- `picking_warn` (was in 16/17/18)
- `plan_to_change_bike` (was in 16/17/18)
- `plan_to_change_car` (was in 16/17/18)
- `property_payment_method_id` (was in 16/17)
- `purchase_warn` (was in 16/17/18)
- `sale_warn` (was in 16/17/18)
- `same_company_registry_partner_id` (was in 16/17)
- `same_vat_partner_id` (was in 16/17)
- `self` (was in 16/17)
- `signup_expiration` (was in 16/17)
- `signup_token` (was in 16/17)
- `signup_url` (was in 16/17)
- `signup_valid` (was in 16/17)
- `starred_message_ids` (was in 17/18)
- `state_id` (was in 16/17)
- `team_id` (was in 16/17)
- `title` (was in 16/17)
- `translated_display_name` (was in 16)
- `ubl_cii_format` (was in 17)
- `user_ids` (was in 16/17)
- `vies_failed_message` (was in 16)
- `vies_vat_to_check` (was in 17/18)

## res.partner.bank
- `aba_routing` (was in 16/17/18)

## res.partner.category
- `child_ids` (was in 16/17)
- `parent_id` (was in 16/17)
- `partner_ids` (was in 16/17)

## res.users
- `address_home_id` (was in 16)
- `address_id` (was in 16/17/18)
- `allocation_count` (was in 16/17/18)
- `allocation_display` (was in 16/17/18)
- `allocation_remaining_display` (was in 16/17/18)
- `attendance_manager_id` (was in 17/18)
- `attendance_state` (was in 16/17/18)
- `birthday` (was in 16/17/18)
- `can_edit` (was in 16/17/18)
- `certificate` (was in 16/17/18)
- `children` (was in 16/17/18)
- `coach_id` (was in 16/17/18)
- `country_of_birth` (was in 16/17/18)
- `current_leave_state` (was in 16/17/18)
- `department_id` (was in 16/17/18)
- `display_extra_hours` (was in 17/18)
- `distance_home_work` (was in 18)
- `distance_home_work_unit` (was in 18)
- `employee_bank_account_id` (was in 16/17/18)
- `employee_cars_count` (was in 16/17/18)
- `employee_country_code` (was in 17/18)
- `employee_country_id` (was in 16/17/18)
- `employee_parent_id` (was in 16/17/18)
- `employee_phone` (was in 16)
- `employee_type` (was in 16/17/18)
- `equipment_count` (was in 16/17/18)
- `equipment_ids` (was in 16/17/18)
- `expense_manager_id` (was in 16/17/18)
- `forum_waiting_posts_count` (was in 16)
- `gender` (was in 16/17/18)
- `google_calendar_account_id` (was in 16/17)
- `groups_id` (was in 16/17/18)
- `hours_last_month` (was in 16/17/18)
- `hours_last_month_display` (was in 16/17/18)
- `hr_icon_display` (was in 16/17/18)
- `hr_presence_state` (was in 16/17/18)
- `identification_id` (was in 16/17/18)
- `is_absent` (was in 16/17/18)
- `is_address_home_a_company` (was in 16)
- `last_activity` (was in 16/17/18)
- `last_activity_time` (was in 16/17/18)
- `last_check_in` (was in 16/17/18)
- `last_check_out` (was in 16/17/18)
- `leave_manager_id` (was in 16/17/18)
- `marital` (was in 16/17/18)
- `microsoft_calendar_account_id` (was in 17)
- `passport_id` (was in 16/17/18)
- `permit_no` (was in 16/17/18)
- `place_of_birth` (was in 16/17/18)
- `private_lang` (was in 16/17/18)
- `request_overtime` (was in 16/17/18)
- `resume_line_ids` (was in 16/17/18)
- `show_leaves` (was in 16/17/18)
- `spouse_birthdate` (was in 16/17/18)
- `spouse_complete_name` (was in 16/17/18)
- `ssnid` (was in 17/18)
- `study_field` (was in 16/17/18)
- `study_school` (was in 16/17/18)
- `target_sales_done` (was in 16/17/18)
- `target_sales_invoiced` (was in 16/17/18)
- `target_sales_won` (was in 16/17/18)
- `total_overtime` (was in 16/17/18)
- `user_group_warning` (was in 16/17/18)
- `visa_no` (was in 16/17/18)

## res.users.settings
- `is_discuss_sidebar_category_livechat_open` (was in 16/17)
- `mute_until_dt` (was in 18)

## resource.calendar.attendance
- `date_from` (was in 16/17/18)
- `date_to` (was in 16/17/18)
- `resource_id` (was in 16/17/18)

## restaurant.floor
- `pos_config_id` (was in 16)

## restaurant.table
- `name` (was in 16/17)

## sale.advance.payment.inv
- `amount_to_invoice` (was in 17/18)
- `deposit_account_id` (was in 16/17)
- `deposit_taxes_id` (was in 16/17)
- `display_invoice_amount_warning` (was in 17/18)
- `product_id` (was in 16/17)

## sale.order
- `access_point_address` (was in 17)
- `analytic_account_id` (was in 16/17)
- `available_product_document_ids` (was in 18)
- `delivery_rating_success` (was in 16/17)
- `procurement_group_id` (was in 16/17/18)
- `sale_order_option_ids` (was in 16/17/18)
- `show_task_button` (was in 17/18)
- `timesheet_ids` (was in 16)

## sale.order.discount
- `tax_ids` (was in 18)

## sale.order.line
- `event_ok` (was in 16)
- `is_event_booth` (was in 16/17/18)
- `option_line_ids` (was in 16/17)
- `price_reduce` (was in 16)
- `product_packaging_id` (was in 16/17/18)
- `product_packaging_qty` (was in 16/17/18)
- `product_uom` (was in 16/17/18)
- `product_uom_category_id` (was in 16/17/18)
- `route_id` (was in 16/17/18)
- `sale_order_option_ids` (was in 16/17/18)
- `tax_id` (was in 16/17/18)

## sale.order.template
- `sale_footer` (was in 17)
- `sale_footer_name` (was in 17)
- `sale_header` (was in 17)
- `sale_header_name` (was in 17)
- `sale_order_template_option_ids` (was in 16/17/18)

## sale.order.template.line
- `product_uom_category_id` (was in 16/17/18)

## sale.report
- `analytic_account_id` (was in 16/17)
- `order_id` (was in 16)
- `product_uom` (was in 16/17/18)

## slide.channel
- `karma_gen_slide_vote` (was in 16)
- `members_done_count` (was in 16)
- `website_background_image_url` (was in 16)

## slide.channel.partner
- `completed` (was in 16)

## sms.composer
- `mass_use_blacklist` (was in 16/17/18)

## spreadsheet.dashboard
- `company_id` (was in 18)
- `data` (was in 16)
- `raw` (was in 16)

## stock.inventory.adjustment.name
- `show_info` (was in 16)

## stock.landed.cost
- `stock_valuation_layer_ids` (was in 16/17/18)

## stock.location
- `comment` (was in 16/17/18)
- `is_a_dock` (was in 18)
- `is_subcontracting_location` (was in 16/17/18)
- `posx` (was in 16/17/18)
- `posy` (was in 16/17/18)
- `posz` (was in 16/17/18)
- `return_location` (was in 16/17)
- `scrap_location` (was in 16/17/18)
- `valuation_in_account_id` (was in 16/17/18)
- `valuation_out_account_id` (was in 16/17/18)

## stock.lot
- `last_delivery_partner_id` (was in 16/17/18)
- `quantity_svl` (was in 18)
- `repair_order_count` (was in 16)
- `repair_order_ids` (was in 16)
- `stock_valuation_layer_ids` (was in 18)
- `value_svl` (was in 18)

## stock.move
- `account_move_ids` (was in 16/17/18)
- `analytic_account_line_id` (was in 16)
- `created_purchase_line_id` (was in 16)
- `description_bom_line` (was in 16/17/18)
- `display_clear_serial` (was in 16)
- `from_immediate_transfer` (was in 16)
- `group_id` (was in 16/17/18)
- `is_done` (was in 16/17/18)
- `move_line_nosuggest_ids` (was in 16)
- `name` (was in 16/17/18)
- `order_finished_lot_id` (was in 16/17/18)
- `package_level_id` (was in 16/17/18)
- `picking_type_entire_packs` (was in 16/17/18)
- `product_packaging_id` (was in 16/17/18)
- `product_packaging_qty` (was in 17/18)
- `product_packaging_quantity` (was in 17/18)
- `product_type` (was in 16/17)
- `product_uom_category_id` (was in 16/17/18)
- `quantity_done` (was in 16)
- `raw_material_task_id` (was in 16)
- `reserved_availability` (was in 16)
- `scrap_ids` (was in 16)
- `scrapped` (was in 16/17/18)
- `show_reserved` (was in 17)
- `show_reserved_availability` (was in 16)
- `stock_valuation_layer_ids` (was in 16/17/18)
- `task_id` (was in 16)

## stock.move.line
- `carrier_name` (was in 16)
- `description_bom_line` (was in 16/17/18)
- `is_initial_demand_editable` (was in 16)
- `package_level_id` (was in 16/17/18)
- `picking_type_entire_packs` (was in 16/17/18)
- `product_packaging_qty` (was in 17/18)
- `product_uom_category_id` (was in 16/17/18)
- `qty_done` (was in 16)
- `reserved_qty` (was in 16)
- `reserved_uom_qty` (was in 16)
- `task_id` (was in 16)

## stock.package.destination
- `picking_id` (was in 16/17/18)

## stock.picking
- `date` (was in 16/17/18)
- `display_action_record_components` (was in 16/17/18)
- `group_id` (was in 16/17/18)
- `has_packages` (was in 16/17/18)
- `hide_picking_type` (was in 16/17)
- `immediate_transfer` (was in 16)
- `is_repairable` (was in 16/17/18)
- `move_ids_without_package` (was in 16/17/18)
- `move_line_exist` (was in 16/17/18)
- `move_line_ids_without_package` (was in 16/17/18)
- `move_line_nosuggest_ids` (was in 16)
- `package_ids` (was in 16/17)
- `package_level_ids` (was in 16/17/18)
- `package_level_ids_details` (was in 16/17/18)
- `show_clear_qty_button` (was in 16/17)
- `show_mark_as_todo` (was in 16)
- `show_reserved` (was in 16/17)
- `show_set_qty_button` (was in 16/17)
- `show_validate` (was in 16)

## stock.picking.batch
- `show_clear_qty_button` (was in 16/17)
- `show_set_qty_button` (was in 16/17)
- `show_validate` (was in 16)

## stock.picking.type
- `default_location_return_id` (was in 17)
- `is_repairable` (was in 16/17/18)
- `return_type_of_ids` (was in 16/17/18)
- `show_reserved` (was in 16/17)
- `use_auto_consume_components_lots` (was in 16/17)

## stock.quant
- `priority` (was in 16/17)

## stock.replenishment.info
- `json_replenishment_history` (was in 16/17/18)

## stock.request.count
- `accounting_date` (was in 16/17/18)
- `set_count` (was in 16/17/18)

## stock.return.picking
- `location_id` (was in 16/17)
- `move_dest_exists` (was in 16/17)
- `original_location_id` (was in 16/17)
- `parent_location_id` (was in 16/17)
- `subcontract_location_id` (was in 16/17)

## stock.route
- `packaging_ids` (was in 16/17/18)
- `packaging_selectable` (was in 16/17/18)

## stock.rule
- `group_id` (was in 16/17/18)
- `group_propagation_option` (was in 16/17/18)
- `propagate_warehouse_id` (was in 16/17/18)

## stock.scrap
- `move_id` (was in 16)
- `product_uom_category_id` (was in 16/17/18)
- `task_id` (was in 16)

## stock.warehouse
- `crossdock_route_id` (was in 16/17/18)
- `return_type_id` (was in 16)
- `subcontracting_dropshipping_to_resupply` (was in 16/17)

## stock.warehouse.orderpoint
- `group_id` (was in 16/17/18)
- `lead_days_date` (was in 16/17/18)
- `manufacturing_visibility_days` (was in 16/17/18)
- `product_supplier_id` (was in 18)
- `purchase_visibility_days` (was in 16/17/18)
- `qty_multiple` (was in 16/17/18)
- `vendor_id` (was in 16/17/18)
- `visibility_days` (was in 16/17/18)

## survey.invite
- `email_from` (was in 16)

## survey.question
- `is_conditional` (was in 16)
- `triggering_answer_id` (was in 16)
- `triggering_question_id` (was in 16)

## timesheets.analysis.report
- `ancestor_task_id` (was in 16)

## uom.uom
- `category_id` (was in 16/17/18)
- `color` (was in 16/17/18)
- `factor_inv` (was in 16/17/18)
- `ratio` (was in 16/17/18)
- `uom_type` (was in 16/17/18)

## utm.campaign
- `ab_testing_total_pc` (was in 16)

## web_tour.tour
- `user_id` (was in 16/17)

## website
- `all_pricelist_ids` (was in 16/17/18)
- `enabled_delivery` (was in 17)
- `enabled_portal_reorder_button` (was in 16/17/18)
- `fiscal_position_id` (was in 17/18)
- `forums_count` (was in 16)
- `prevent_zero_price_sale_text` (was in 16/17/18)
- `pricelist_id` (was in 16/17/18)

## website.controller.page
- `page_name` (was in 17)
- `page_type` (was in 17)

## website.page.properties
- `groups_id` (was in 18)

## website.visitor
- `mail_channel_ids` (was in 16)
