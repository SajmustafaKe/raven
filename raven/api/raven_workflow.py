import frappe
from frappe import _
from datetime import datetime, timedelta


@frappe.whitelist()
def execute_workflow_rules():
	"""Execute all active workflow rules"""
	try:
		rules = frappe.get_all(
			"Raven Workflow Rule",
			filters={"active": 1},
			fields=["name", "rule_type", "conditions", "actions"]
		)

		executed_count = 0
		for rule in rules:
			try:
				if execute_single_rule(rule):
					executed_count += 1
			except Exception as e:
				frappe.log_error("Error executing workflow rule {}: {}".format(rule.name, str(e)))

		return {"success": True, "executed_rules": executed_count}

	except Exception as e:
		frappe.log_error("Error executing workflow rules: {}".format(str(e)))
		return {"success": False, "error": str(e)}


def execute_single_rule(rule):
	"""Execute a single workflow rule"""
	rule_doc = frappe.get_doc("Raven Workflow Rule", rule.name)

	if rule.rule_type == "Task Status Automation":
		return execute_task_status_rule(rule_doc)
	elif rule.rule_type == "Project Status Automation":
		return execute_project_status_rule(rule_doc)
	elif rule.rule_type == "Task Assignment Automation":
		return execute_task_assignment_rule(rule_doc)
	elif rule.rule_type == "Overdue Task Automation":
		return execute_overdue_task_rule(rule_doc)

	return False


def execute_task_status_rule(rule):
	"""Execute task status automation rule"""
	conditions = frappe.parse_json(rule.conditions)
	actions = frappe.parse_json(rule.actions)

	# Build filters from conditions
	filters = {}
	if conditions.get("status"):
		filters["status"] = conditions["status"]
	if conditions.get("priority"):
		filters["priority"] = conditions["priority"]
	if conditions.get("project"):
		filters["project"] = conditions["project"]
	if conditions.get("assigned_to"):
		filters["assigned_to"] = conditions["assigned_to"]

	# Check time-based conditions
	if conditions.get("overdue_days"):
		overdue_date = datetime.now() - timedelta(days=int(conditions["overdue_days"]))
		filters["due_date"] = ["<", overdue_date.strftime("%Y-%m-%d")]

	tasks = frappe.get_all("Raven Task", filters=filters, fields=["name"])

	executed = False
	for task in tasks:
		try:
			task_doc = frappe.get_doc("Raven Task", task.name)

			# Execute actions
			if actions.get("new_status"):
				old_status = task_doc.status
				task_doc.status = actions["new_status"]
				task_doc.save()

				# Log the automation
				log_workflow_execution(rule.name, "Raven Task", task.name,
					"Status changed from {} to {}".format(old_status, actions["new_status"]))

				executed = True

			if actions.get("assign_to"):
				old_assigned = task_doc.assigned_to
				task_doc.assigned_to = actions["assign_to"]
				task_doc.save()

				log_workflow_execution(rule.name, "Raven Task", task.name,
					"Assigned from {} to {}".format(old_assigned or "Unassigned", actions["assign_to"]))

				executed = True

		except Exception as e:
			frappe.log_error("Error executing task rule on {}: {}".format(task.name, str(e)))

	return executed


def execute_project_status_rule(rule):
	"""Execute project status automation rule"""
	conditions = frappe.parse_json(rule.conditions)
	actions = frappe.parse_json(rule.actions)

	filters = {}
	if conditions.get("status"):
		filters["status"] = conditions["status"]
	if conditions.get("priority"):
		filters["priority"] = conditions["priority"]

	# Check if all tasks in project are completed
	if conditions.get("all_tasks_completed"):
		# This would require more complex logic to check project task completion
		pass

	projects = frappe.get_all("Raven Project", filters=filters, fields=["name"])

	executed = False
	for project in projects:
		try:
			project_doc = frappe.get_doc("Raven Project", project.name)

			if actions.get("new_status"):
				old_status = project_doc.status
				project_doc.status = actions["new_status"]
				project_doc.save()

				log_workflow_execution(rule.name, "Raven Project", project.name,
					"Status changed from {} to {}".format(old_status, actions["new_status"]))

				executed = True

		except Exception as e:
			frappe.log_error("Error executing project rule on {}: {}".format(project.name, str(e)))

	return executed


def execute_task_assignment_rule(rule):
	"""Execute task assignment automation rule"""
	conditions = frappe.parse_json(rule.conditions)
	actions = frappe.parse_json(rule.actions)

	filters = {}
	if conditions.get("status"):
		filters["status"] = conditions["status"]
	if conditions.get("priority"):
		filters["priority"] = conditions["priority"]
	if conditions.get("project"):
		filters["project"] = conditions["project"]
	if conditions.get("assigned_to"):
		filters["assigned_to"] = ["=", ""]  # Unassigned tasks

	tasks = frappe.get_all("Raven Task", filters=filters, fields=["name"])

	executed = False
	for task in tasks:
		try:
			task_doc = frappe.get_doc("Raven Task", task.name)

			if actions.get("assign_to"):
				task_doc.assigned_to = actions["assign_to"]
				task_doc.save()

				log_workflow_execution(rule.name, "Raven Task", task.name,
					"Auto-assigned to {}".format(actions["assign_to"]))

				executed = True

		except Exception as e:
			frappe.log_error("Error executing assignment rule on {}: {}".format(task.name, str(e)))

	return executed


def execute_overdue_task_rule(rule):
	"""Execute overdue task automation rule"""
	conditions = frappe.parse_json(rule.conditions)
	actions = frappe.parse_json(rule.actions)

	overdue_days = conditions.get("overdue_days", 1)
	overdue_date = datetime.now() - timedelta(days=overdue_days)

	filters = {
		"due_date": ["<", overdue_date.strftime("%Y-%m-%d")],
		"status": ["!=", "Completed"]
	}

	if conditions.get("priority"):
		filters["priority"] = conditions["priority"]

	tasks = frappe.get_all("Raven Task", filters=filters, fields=["name"])

	executed = False
	for task in tasks:
		try:
			task_doc = frappe.get_doc("Raven Task", task.name)

			if actions.get("escalate_priority"):
				old_priority = task_doc.priority
				task_doc.priority = actions["escalate_priority"]
				task_doc.save()

				log_workflow_execution(rule.name, "Raven Task", task.name,
					"Priority escalated from {} to {}".format(old_priority, actions["escalate_priority"]))

				executed = True

			if actions.get("notify_users") and actions.get("notify_users"):
				# Send notifications to specified users
				for user in actions["notify_users"]:
					from raven.api.raven_notifications import create_notification
					create_notification(
						recipient=user,
						title="Overdue Task Alert",
						message="Task '{}' is {} days overdue".format(task_doc.task_title, overdue_days),
						document_type="Raven Task",
						document_name=task.name
					)

				executed = True

		except Exception as e:
			frappe.log_error("Error executing overdue rule on {}: {}".format(task.name, str(e)))

	return executed


def log_workflow_execution(rule_name, document_type, document_name, action_description):
	"""Log workflow rule execution"""
	try:
		log = frappe.get_doc({
			"doctype": "Raven Workflow Log",
			"rule": rule_name,
			"document_type": document_type,
			"document_name": document_name,
			"action_description": action_description,
			"executed_by": frappe.session.user,
			"execution_time": frappe.utils.now_datetime()
		})
		log.insert()

	except Exception as e:
		frappe.log_error("Error logging workflow execution: {}".format(str(e)))


@frappe.whitelist(methods=["POST"])
def create_workflow_rule(rule_data):
	"""Create a new workflow rule"""
	try:
		rule = frappe.get_doc({
			"doctype": "Raven Workflow Rule",
			"rule_name": rule_data.get("rule_name"),
			"rule_type": rule_data.get("rule_type"),
			"description": rule_data.get("description"),
			"conditions": frappe.as_json(rule_data.get("conditions", {})),
			"actions": frappe.as_json(rule_data.get("actions", {})),
			"active": rule_data.get("active", 1)
		})
		rule.insert()

		return {"success": True, "rule": rule.as_dict()}

	except Exception as e:
		frappe.log_error("Error creating workflow rule: {}".format(str(e)))
		frappe.throw(_("Failed to create workflow rule: {0}").format(str(e)))


@frappe.whitelist()
def get_workflow_rules():
	"""Get all workflow rules"""
	try:
		rules = frappe.get_all(
			"Raven Workflow Rule",
			fields=["name", "rule_name", "rule_type", "description", "active", "creation", "modified"],
			order_by="creation desc"
		)

		return rules

	except Exception as e:
		frappe.log_error("Error getting workflow rules: {}".format(str(e)))
		return []