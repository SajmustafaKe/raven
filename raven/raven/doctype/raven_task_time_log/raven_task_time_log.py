# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class RavenTaskTimeLog(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		date: DF.Date
		description: DF.SmallText | None
		hours: DF.Float
		logged_date: DF.Datetime
		task: DF.Link
		user: DF.Link
	# end: auto-generated types

	pass