import frappe
from frappe import _


@frappe.whitelist()
def advanced_search(filters=None, search_text=None, sort_by="modified", sort_order="desc", limit=50, offset=0):
	"""Advanced search for projects and tasks with multiple filters"""
	try:
		filters = frappe.parse_json(filters) if filters else {}

		# Search in projects
		project_filters = {}
		task_filters = {}

		# Apply common filters
		if filters.get("status"):
			project_filters["status"] = ["in", filters["status"]]
			task_filters["status"] = ["in", filters["status"]]

		if filters.get("priority"):
			project_filters["priority"] = ["in", filters["priority"]]
			task_filters["priority"] = ["in", filters["priority"]]

		if filters.get("assigned_to"):
			task_filters["assigned_to"] = ["in", filters["assigned_to"]]

		if filters.get("project_manager"):
			project_filters["project_manager"] = ["in", filters["project_manager"]]

		if filters.get("team_member"):
			# Special handling for team members
			team_projects = frappe.get_all(
				"Raven Project Member",
				filters={"user": ["in", filters["team_member"]]},
				fields=["parent"]
			)
			if team_projects:
				project_ids = [p.parent for p in team_projects]
				project_filters["name"] = ["in", project_ids]

		# Date range filters
		if filters.get("start_date_from"):
			project_filters["start_date"] = [">=", filters["start_date_from"]]
		if filters.get("start_date_to"):
			if "start_date" in project_filters:
				project_filters["start_date"].append("<=")
				project_filters["start_date"].append(filters["start_date_to"])
			else:
				project_filters["start_date"] = ["<=", filters["start_date_to"]]

		if filters.get("due_date_from"):
			task_filters["due_date"] = [">=", filters["due_date_from"]]
		if filters.get("due_date_to"):
			if "due_date" in task_filters:
				task_filters["due_date"].append("<=")
				task_filters["due_date"].append(filters["due_date_to"])
			else:
				task_filters["due_date"] = ["<=", filters["due_date_to"]]

		# Text search
		if search_text and search_text.strip():
			search_term = "%{}%".format(search_text.strip())

			# Search in project titles and descriptions
			project_filters["project_title"] = ["like", search_term]

			# Search in task titles and descriptions
			task_filters["task_title"] = ["like", search_term]

		# Get projects
		projects = []
		if not filters.get("type") or filters["type"] == "projects":
			project_fields = [
				"name", "project_title", "description", "status", "priority",
				"progress_percentage", "start_date", "end_date", "project_manager",
				"channel", "creation", "modified"
			]

			projects_data = frappe.get_all(
				"Raven Project",
				filters=project_filters,
				fields=project_fields,
				order_by="{} {}".format(sort_by, sort_order),
				limit=limit,
				start=offset
			)

			# Add team members to projects
			for project in projects_data:
				team_members = frappe.get_all(
					"Raven Project Member",
					filters={"parent": project.name, "parenttype": "Raven Project"},
					fields=["user"]
				)
				project["team_members"] = [member.user for member in team_members]
				project["type"] = "project"

			projects = projects_data

		# Get tasks
		tasks = []
		if not filters.get("type") or filters["type"] == "tasks":
			task_fields = [
				"name", "task_title", "description", "status", "priority",
				"assigned_to", "due_date", "estimated_hours", "actual_hours",
				"project", "parent_task", "creation", "modified"
			]

			tasks_data = frappe.get_all(
				"Raven Task",
				filters=task_filters,
				fields=task_fields,
				order_by="{} {}".format(sort_by, sort_order),
				limit=limit,
				start=offset
			)

			# Add project info to tasks
			for task in tasks_data:
				if task.project:
					try:
						project_info = frappe.get_value(
							"Raven Project",
							task.project,
							["project_title", "status"]
						)
						if project_info:
							task["project_title"] = project_info[0]
							task["project_status"] = project_info[1]
					except:
						pass
				task["type"] = "task"

			tasks = tasks_data

		# Combine and sort results
		results = projects + tasks

		# Apply final sorting if needed
		if sort_by and sort_order:
			reverse = sort_order.lower() == "desc"
			results.sort(key=lambda x: x.get(sort_by, ""), reverse=reverse)

		# Apply limit after combining
		results = results[:limit]

		return {
			"results": results,
			"total_projects": len(projects),
			"total_tasks": len(tasks),
			"total_results": len(results)
		}

	except Exception as e:
		frappe.log_error("Error in advanced search: {}".format(str(e)))
		return {"results": [], "total_projects": 0, "total_tasks": 0, "total_results": 0}


@frappe.whitelist()
def get_search_filters():
	"""Get available filter options for search"""
	try:
		# Get unique statuses
		project_statuses = frappe.get_all(
			"Raven Project",
			fields=["distinct status"],
			filters={"status": ["!=", ""]}
		)
		task_statuses = frappe.get_all(
			"Raven Task",
			fields=["distinct status"],
			filters={"status": ["!=", ""]}
		)

		# Get unique priorities
		project_priorities = frappe.get_all(
			"Raven Project",
			fields=["distinct priority"],
			filters={"priority": ["!=", ""]}
		)
		task_priorities = frappe.get_all(
			"Raven Task",
			fields=["distinct priority"],
			filters={"priority": ["!=", ""]}
		)

		# Get users
		users = frappe.get_all(
			"User",
			fields=["name", "full_name"],
			filters={"enabled": 1},
			order_by="full_name"
		)

		return {
			"statuses": list(set([s.status for s in project_statuses + task_statuses])),
			"priorities": list(set([p.priority for p in project_priorities + task_priorities])),
			"users": users,
			"types": ["projects", "tasks", "all"]
		}

	except Exception as e:
		frappe.log_error("Error getting search filters: {}".format(str(e)))
		return {"statuses": [], "priorities": [], "users": [], "types": []}


@frappe.whitelist()
def save_search_filter(filter_name, filters, search_text=None, is_default=0):
	"""Save a search filter for reuse"""
	try:
		# Check if filter already exists for user
		existing = frappe.get_all(
			"Raven Saved Search",
			filters={
				"user": frappe.session.user,
				"filter_name": filter_name
			}
		)

		if existing:
			frappe.throw(_("Filter with this name already exists"))

		saved_search = frappe.get_doc({
			"doctype": "Raven Saved Search",
			"user": frappe.session.user,
			"filter_name": filter_name,
			"filters": frappe.as_json(filters),
			"search_text": search_text or "",
			"is_default": is_default
		})
		saved_search.insert()

		return {"success": True, "saved_search": saved_search.as_dict()}

	except Exception as e:
		frappe.log_error("Error saving search filter: {}".format(str(e)))
		frappe.throw(_("Failed to save search filter: {0}").format(str(e)))


@frappe.whitelist()
def get_saved_searches():
	"""Get saved searches for current user"""
	try:
		searches = frappe.get_all(
			"Raven Saved Search",
			filters={"user": frappe.session.user},
			fields=["name", "filter_name", "filters", "search_text", "is_default", "creation"],
			order_by="is_default desc, creation desc"
		)

		# Parse filters JSON
		for search in searches:
			try:
				search["filters"] = frappe.parse_json(search["filters"])
			except:
				search["filters"] = {}

		return searches

	except Exception as e:
		frappe.log_error("Error getting saved searches: {}".format(str(e)))
		return []


@frappe.whitelist(methods=["POST"])
def delete_saved_search(search_name):
	"""Delete a saved search"""
	try:
		search = frappe.get_doc("Raven Saved Search", search_name)

		# Check ownership
		if search.user != frappe.session.user:
			frappe.throw(_("Not permitted"))

		search.delete()

		return {"success": True}

	except Exception as e:
		frappe.log_error("Error deleting saved search: {}".format(str(e)))
		frappe.throw(_("Failed to delete saved search: {0}").format(str(e)))