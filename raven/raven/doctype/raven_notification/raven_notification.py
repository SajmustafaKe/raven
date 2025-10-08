# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class RavenNotification(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		channel_id: DF.Link | None
		creation: DF.Datetime
		document_name: DF.DynamicLink | None
		document_type: DF.Link | None
		message: DF.SmallText
		read: DF.Check
		recipient: DF.Link
		title: DF.Data
	# end: auto-generated types

	pass