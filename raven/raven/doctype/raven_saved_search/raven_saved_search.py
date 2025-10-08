# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class RavenSavedSearch(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		filter_name: DF.Data
		filters: DF.Code | None
		is_default: DF.Check
		search_text: DF.Data | None
		user: DF.Link
	# end: auto-generated types

	pass