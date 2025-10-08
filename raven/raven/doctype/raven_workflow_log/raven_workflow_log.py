# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class RavenWorkflowLog(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		action_description: DF.SmallText
		document_name: DF.DynamicLink
		document_type: DF.Link
		executed_by: DF.Link
		execution_time: DF.Datetime
		rule: DF.Link
	# end: auto-generated types

	pass