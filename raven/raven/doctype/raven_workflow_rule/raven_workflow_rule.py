# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class RavenWorkflowRule(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		active: DF.Check
		actions: DF.Code | None
		conditions: DF.Code | None
		description: DF.SmallText | None
		rule_name: DF.Data
		rule_type: DF.Literal["Task Status Automation", "Project Status Automation", "Task Assignment Automation", "Overdue Task Automation"]
	# end: auto-generated types

	pass