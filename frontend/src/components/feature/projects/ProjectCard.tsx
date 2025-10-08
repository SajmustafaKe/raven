import { Box, Card, Flex, Text, Badge, Progress, Button, Dialog, TextField, TextArea, Select } from '@radix-ui/themes'
import { BiCalendar, BiUser, BiCheckCircle, BiTime, BiRightArrowAlt, BiChevronDown, BiChevronUp, BiPlus, BiMessage } from 'react-icons/bi'
import { useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { useFrappeGetCall, useFrappeCreateDoc, useFrappePostCall } from 'frappe-react-sdk'
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@radix-ui/react-collapsible'
import { toast } from 'sonner'

interface ProjectCardProps {
  project: {
    name: string
    project_title: string
    description?: string
    start_date?: string
    end_date?: string
    priority: string
    status: string
    progress_percentage: number
    project_manager?: string
    team_members?: string[]
    channel?: string
  }
}

export const ProjectCard = ({ project }: ProjectCardProps) => {
  const navigate = useNavigate()
  const [showTasks, setShowTasks] = useState(false)
  const [showMessages, setShowMessages] = useState(false)
  const [showCreateTask, setShowCreateTask] = useState(false)
  const [showUpdateTask, setShowUpdateTask] = useState(false)
  const [showUpdateProject, setShowUpdateProject] = useState(false)
  const [selectedTask, setSelectedTask] = useState<any>(null)
  const [taskForm, setTaskForm] = useState({
    title: '',
    description: '',
    assigned_to: 'unassigned',
    priority: 'Medium',
    due_date: ''
  })
  const [updateForm, setUpdateForm] = useState({
    status: 'Open',
    comment: '',
    attachments: [] as File[]
  })
  const [projectUpdateForm, setProjectUpdateForm] = useState({
    status: project.status || 'Planning'
  })
  const [showTimeLog, setShowTimeLog] = useState(false)
  const [timeLogForm, setTimeLogForm] = useState({
    task: '',
    hours: '',
    description: '',
    date: new Date().toISOString().split('T')[0]
  })

  const { data: channelMembers, isLoading: membersLoading } = useFrappeGetCall<{
    message: Record<string, {
      name: string
      full_name: string
      user_image: string
      first_name: string
    }>
  }>('raven.api.get_channel_members', {
    channel_id: project.channel
  }, {
    enabled: !!project.channel && project.channel.trim() !== '' && showCreateTask
  })

  const { createDoc: createTaskDoc, loading: taskCreating } = useFrappeCreateDoc()

  const { call: updateTaskCall, loading: taskUpdating } = useFrappePostCall('raven.api.raven_task.update_task_with_comment')

  const { call: updateProjectCall, loading: projectUpdating } = useFrappePostCall('raven.api.raven_project.update_project_status')

  const { call: logTimeCall, loading: timeLogging } = useFrappePostCall('raven.api.raven_time_tracking.log_task_time')

  const { data: tasks, isLoading: tasksLoading } = useFrappeGetCall<{
    message: Array<{
      name: string
      task_title: string
      status: string
      priority: string
      assigned_to: string
      due_date: string
      estimated_hours: number
      actual_hours: number
    }>
  }>('raven.api.get_project_tasks', {
    project_name: project.name,
  }, {
    enabled: showTasks
  })

  const { data: messages, isLoading: messagesLoading } = useFrappeGetCall<{
    message: Array<{
      name: string
      text: string
      creation: string
      owner: string
      user_full_name: string
      user_image: string
      message_type: string
      is_reply: number
      is_edited: number
    }>
  }>('raven.api.get_project_messages', {
    project_name: project.name,
    limit: 10
  }, {
    enabled: showMessages
  })

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'Critical': return 'red'
      case 'High': return 'orange'
      case 'Medium': return 'yellow'
      case 'Low': return 'gray'
      default: return 'gray'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Completed': return 'green'
      case 'In Progress': return 'blue'
      case 'On Hold': return 'orange'
      case 'Cancelled': return 'red'
      default: return 'gray'
    }
  }

  const handleViewProject = () => {
    setShowTasks(!showTasks)
  }

  const handleCreateTask = async (e: React.FormEvent) => {
    e.preventDefault()

    // Validate required fields
    if (!taskForm.title.trim()) {
      toast.error('Task title is required')
      return
    }

    try {
      const taskData: any = {
        task_title: taskForm.title.trim(),
        description: taskForm.description.trim() || undefined,
        project: project.name,
        priority: taskForm.priority,
        status: 'Open'
      }

      // Only add assigned_to if it's not empty and not "unassigned"
      if (taskForm.assigned_to.trim() && taskForm.assigned_to !== 'unassigned') {
        taskData.assigned_to = taskForm.assigned_to.trim()
      }

      // Only add due_date if it's not empty
      if (taskForm.due_date) {
        taskData.due_date = taskForm.due_date
      }

      console.log('Creating task with data:', taskData)

      await createTaskDoc('Raven Task', taskData)

      toast.success('Task created successfully!')
      setShowCreateTask(false)
      setTaskForm({ title: '', description: '', assigned_to: 'unassigned', priority: 'Medium', due_date: '' })

      // Refresh tasks by triggering a re-fetch
      window.location.reload()
    } catch (error: any) {
      console.error('Task creation error:', error)
      const errorMessage = error?.message || error?.data?.message || 'Unknown error'
      toast.error(`Failed to create task: ${errorMessage}`)
    }
  }

  const handleUpdateTask = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!selectedTask) return

    try {
      // Update task with status, comment, and attachments
      await updateTaskCall({
        task_name: selectedTask.name,
        status: updateForm.status,
        comment: updateForm.comment.trim() || null,
        attachments: null // TODO: Implement proper file upload
      })

      toast.success('Task updated successfully!')
      setShowUpdateTask(false)
      setSelectedTask(null)
      setUpdateForm({ status: 'Open', comment: '', attachments: [] })

      // Refresh tasks
      window.location.reload()
    } catch (error: any) {
      console.error('Task update error:', error)
      const errorMessage = error?.message || error?.data?.message || 'Unknown error'
      toast.error(`Failed to update task: ${errorMessage}`)
    }
  }

  const handleUpdateProject = async (e: React.FormEvent) => {
    e.preventDefault()

    try {
      await updateProjectCall({
        project_name: project.name,
        status: projectUpdateForm.status
      })

      toast.success('Project status updated successfully!')
      setShowUpdateProject(false)

      // Refresh the page to show updated status
      window.location.reload()
    } catch (error: any) {
      console.error('Project update error:', error)
      const errorMessage = error?.message || error?.data?.message || 'Unknown error'
      toast.error(`Failed to update project: ${errorMessage}`)
    }
  }

  const handleLogTime = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!timeLogForm.task || !timeLogForm.hours) {
      toast.error('Task and hours are required')
      return
    }

    try {
      await logTimeCall({
        task_name: timeLogForm.task,
        hours: timeLogForm.hours,
        description: timeLogForm.description,
        date: timeLogForm.date
      })

      toast.success('Time logged successfully!')
      setShowTimeLog(false)
      setTimeLogForm({
        task: '',
        hours: '',
        description: '',
        date: new Date().toISOString().split('T')[0]
      })

      // Refresh tasks to show updated time
      if (showTasks) {
        // This will trigger a re-fetch of tasks
        window.location.reload()
      }
    } catch (error: any) {
      console.error('Time logging error:', error)
      const errorMessage = error?.message || error?.data?.message || 'Unknown error'
      toast.error(`Failed to log time: ${errorMessage}`)
    }
  }

  return (
    <>
      <Card className="hover:shadow-lg transition-shadow cursor-pointer" onClick={handleViewProject}>
      <Flex direction="column" gap="3">
        {/* Header */}
        <Flex justify="between" align="start">
          <Box>
            <Text size="4" weight="bold" className="line-clamp-1">
              {project.project_title}
            </Text>
            {project.description && (
              <Text size="2" color="gray" className="line-clamp-2 mt-1">
                {project.description}
              </Text>
            )}
            <Flex align="center" gap="2" mt="2">
              <Badge color={getStatusColor(project.status)} size="1">
                {project.status}
              </Badge>
              <Button 
                size="1" 
                variant="outline" 
                onClick={(e) => {
                  e.stopPropagation()
                  setProjectUpdateForm({ status: project.status })
                  setShowUpdateProject(true)
                }}
              >
                Update Status
              </Button>
            </Flex>
          </Box>
          <Badge color={getPriorityColor(project.priority)} size="1">
            {project.priority}
          </Badge>
        </Flex>

        {/* Progress */}
        <Box>
          <Flex justify="between" align="center" mb="2">
            <Text size="2" color="gray">Progress</Text>
            <Text size="2" weight="medium">{project.progress_percentage}%</Text>
          </Flex>
          <Progress value={project.progress_percentage} />
        </Box>

        {/* Stats */}
        <Flex gap="4">
          <Flex align="center" gap="1">
            <BiUser size={16} className="text-blue-600" />
            <Text size="2">{project.team_members?.length || 0} members</Text>
          </Flex>
        </Flex>

        {/* Dates */}
        <Flex gap="3">
          {project.start_date && (
            <Flex align="center" gap="1">
              <BiCalendar size={14} className="text-gray-500" />
              <Text size="1" color="gray">
                Start: {new Date(project.start_date).toLocaleDateString()}
              </Text>
            </Flex>
          )}

          {project.end_date && (
            <Flex align="center" gap="1">
              <BiTime size={14} className="text-gray-500" />
              <Text size="1" color="gray">
                End: {new Date(project.end_date).toLocaleDateString()}
              </Text>
            </Flex>
          )}
        </Flex>

        {/* Tasks Section */}
        <Box>
          <Collapsible open={showTasks} onOpenChange={setShowTasks}>
            <CollapsibleTrigger asChild>
              <Button variant="ghost" size="1" className="w-full justify-between p-2">
                <Flex align="center" gap="2">
                  <BiCheckCircle size={16} />
                  <Text size="2">Tasks ({tasks?.message?.length || 0})</Text>
                </Flex>
                {showTasks ? <BiChevronUp size={16} /> : <BiChevronDown size={16} />}
              </Button>
            </CollapsibleTrigger>
            <CollapsibleContent>
              <Box className="mt-2 space-y-2">
                {tasksLoading ? (
                  <Text size="2" color="gray">Loading tasks...</Text>
                ) : tasks?.message && tasks.message.length > 0 ? (
                  tasks.message.slice(0, 3).map((task) => (
                    <Flex key={task.name} align="center" gap="2" className="p-2 bg-gray-50 dark:bg-gray-800 rounded">
                      <Badge
                        color={
                          task.status === 'Completed' ? 'green' :
                          task.status === 'In Progress' ? 'blue' :
                          task.status === 'In Review' ? 'purple' : 'gray'
                        }
                        size="1"
                      >
                        {task.status}
                      </Badge>
                      <Box style={{ flex: 1 }}>
                        <Text size="2" weight="medium" className="line-clamp-1">
                          {task.task_title}
                        </Text>
                        {task.assigned_to && (
                          <Text size="1" color="gray">
                            Assigned to: {task.assigned_to}
                          </Text>
                        )}
                      </Box>
                      <Button 
                        size="1" 
                        variant="ghost" 
                        onClick={(e) => {
                          e.stopPropagation()
                          setSelectedTask(task)
                          setUpdateForm({ status: task.status, comment: '', attachments: [] })
                          setShowUpdateTask(true)
                        }}
                      >
                        Update
                      </Button>
                      <Button 
                        size="1" 
                        variant="ghost" 
                        color="blue"
                        onClick={(e) => {
                          e.stopPropagation()
                          setTimeLogForm(prev => ({ ...prev, task: task.name }))
                          setShowTimeLog(true)
                        }}
                      >
                        <BiTime size={14} />
                      </Button>
                    </Flex>
                  ))
                ) : (
                  <Text size="2" color="gray">No tasks yet</Text>
                )}
                <Button size="1" variant="outline" className="w-full mt-2" onClick={() => setShowCreateTask(true)}>
                  <BiPlus size={14} className="mr-1" />
                  Add Task
                </Button>
              </Box>
            </CollapsibleContent>
          </Collapsible>
        </Box>

        {/* Messages Section */}
        {project.channel && (
          <Box>
            <Collapsible open={showMessages} onOpenChange={setShowMessages}>
              <CollapsibleTrigger asChild>
                <Button variant="ghost" size="1" className="w-full justify-between p-2">
                  <Flex align="center" gap="2">
                    <BiRightArrowAlt size={16} />
                    <Text size="2">Messages ({messages?.message?.length || 0})</Text>
                  </Flex>
                  {showMessages ? <BiChevronUp size={16} /> : <BiChevronDown size={16} />}
                </Button>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <Box className="mt-2 space-y-2">
                  {messagesLoading ? (
                    <Text size="2" color="gray">Loading messages...</Text>
                  ) : messages?.message && messages.message.length > 0 ? (
                    messages.message.slice(0, 5).map((message) => (
                      <Flex key={message.name} align="start" gap="2" className="p-2 bg-gray-50 dark:bg-gray-800 rounded">
                        {message.user_image ? (
                          <img
                            src={message.user_image}
                            alt={message.user_full_name}
                            className="w-6 h-6 rounded-full flex-shrink-0"
                          />
                        ) : (
                          <BiUser size={16} className="text-gray-400 flex-shrink-0" />
                        )}
                        <Box style={{ flex: 1 }}>
                          <Flex align="center" gap="2" mb="1">
                            <Text size="2" weight="medium">{message.user_full_name}</Text>
                            <Text size="1" color="gray">
                              {new Date(message.creation).toLocaleDateString()}
                            </Text>
                          </Flex>
                          <Text size="2" className="line-clamp-2">
                            {message.text || 'File attachment'}
                          </Text>
                        </Box>
                      </Flex>
                    ))
                  ) : (
                    <Text size="2" color="gray">No messages yet</Text>
                  )}
                </Box>
              </CollapsibleContent>
            </Collapsible>
          </Box>
        )}

      </Flex>
    </Card>

    {/* Create Task Dialog */}
    <Dialog.Root open={showCreateTask} onOpenChange={setShowCreateTask}>
      <Dialog.Content style={{ maxWidth: 500 }}>
        <Dialog.Title>Create New Task</Dialog.Title>
        <Dialog.Description>
          Create a new task for project: {project.project_title}
        </Dialog.Description>

        <form onSubmit={handleCreateTask}>
          <Flex direction="column" gap="4" mt="4">
            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Task Title *
              </Text>
              <TextField.Root
                placeholder="Enter task title"
                value={taskForm.title}
                onChange={(e) => setTaskForm(prev => ({ ...prev, title: e.target.value }))}
                required
              />
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Description
              </Text>
              <TextArea
                placeholder="Describe the task"
                value={taskForm.description}
                onChange={(e) => setTaskForm(prev => ({ ...prev, description: e.target.value }))}
                rows={3}
              />
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Assigned To
              </Text>
              <Select.Root 
                value={taskForm.assigned_to} 
                onValueChange={(value) => setTaskForm(prev => ({ ...prev, assigned_to: value }))}
                disabled={membersLoading}
              >
                <Select.Trigger placeholder={membersLoading ? "Loading members..." : "Select a member"} />
                <Select.Content>
                  <Select.Item value="unassigned">Unassigned</Select.Item>
                  {channelMembers?.message && Object.entries(channelMembers.message).map(([userId, member]) => (
                    <Select.Item key={userId} value={userId}>
                      {member.full_name || member.first_name || userId}
                    </Select.Item>
                  ))}
                </Select.Content>
              </Select.Root>
            </Box>

            <Flex gap="3">
              <Box style={{ flex: 1 }}>
                <Text as="label" size="2" weight="medium" mb="1">
                  Priority
                </Text>
                <Select.Root value={taskForm.priority} onValueChange={(value) => setTaskForm(prev => ({ ...prev, priority: value }))}>
                  <Select.Trigger />
                  <Select.Content>
                    <Select.Item value="Low">Low</Select.Item>
                    <Select.Item value="Medium">Medium</Select.Item>
                    <Select.Item value="High">High</Select.Item>
                    <Select.Item value="Critical">Critical</Select.Item>
                  </Select.Content>
                </Select.Root>
              </Box>

              <Box style={{ flex: 1 }}>
                <Text as="label" size="2" weight="medium" mb="1">
                  Due Date
                </Text>
                <TextField.Root
                  type="date"
                  value={taskForm.due_date}
                  onChange={(e) => setTaskForm(prev => ({ ...prev, due_date: e.target.value }))}
                />
              </Box>
            </Flex>
          </Flex>

          <Flex gap="3" mt="6" justify="end">
            <Dialog.Close>
              <Button variant="soft" color="gray">
                Cancel
              </Button>
            </Dialog.Close>
            <Button type="submit" disabled={taskCreating}>
              {taskCreating ? 'Creating...' : 'Create Task'}
            </Button>
          </Flex>
        </form>
      </Dialog.Content>
    </Dialog.Root>

    {/* Update Task Dialog */}
    <Dialog.Root open={showUpdateTask} onOpenChange={setShowUpdateTask}>
      <Dialog.Content style={{ maxWidth: 500 }}>
        <Dialog.Title>Update Task</Dialog.Title>
        <Dialog.Description>
          Update progress for: {selectedTask?.task_title}
        </Dialog.Description>

        <form onSubmit={handleUpdateTask}>
          <Flex direction="column" gap="4" mt="4">
            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Status
              </Text>
              <Select.Root value={updateForm.status} onValueChange={(value) => setUpdateForm(prev => ({ ...prev, status: value }))}>
                <Select.Trigger />
                <Select.Content>
                  <Select.Item value="Open">Open</Select.Item>
                  <Select.Item value="In Progress">In Progress</Select.Item>
                  <Select.Item value="In Review">In Review</Select.Item>
                  <Select.Item value="Completed">Completed</Select.Item>
                  <Select.Item value="Cancelled">Cancelled</Select.Item>
                </Select.Content>
              </Select.Root>
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Comment/Update
              </Text>
              <TextArea
                placeholder="Add a comment about this update..."
                value={updateForm.comment}
                onChange={(e) => setUpdateForm(prev => ({ ...prev, comment: e.target.value }))}
                rows={3}
              />
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Attachments
              </Text>
              <div className="mt-1">
                <input
                  type="file"
                  multiple
                  onChange={(e) => {
                    const files = Array.from(e.target.files || [])
                    setUpdateForm(prev => ({ ...prev, attachments: files }))
                  }}
                  className="w-full p-2 border rounded"
                  aria-label="Select files to attach"
                />
              </div>
              {updateForm.attachments.length > 0 && (
                <Text size="1" color="gray" mt="1">
                  {updateForm.attachments.length} file(s) selected
                </Text>
              )}
            </Box>
          </Flex>

          <Flex gap="3" mt="6" justify="end">
            <Dialog.Close>
              <Button variant="soft" color="gray">
                Cancel
              </Button>
            </Dialog.Close>
            <Button type="submit" disabled={taskCreating}>
              {taskCreating ? 'Updating...' : 'Update Task'}
            </Button>
          </Flex>
        </form>
      </Dialog.Content>
    </Dialog.Root>

    {/* Project Update Dialog */}
    <Dialog.Root open={showUpdateProject} onOpenChange={setShowUpdateProject}>
      <Dialog.Content maxWidth="450px">
        <Dialog.Title>Update Project Status</Dialog.Title>
        <Dialog.Description>
          Change the status of project "{project.project_title}"
        </Dialog.Description>

        <form onSubmit={handleUpdateProject}>
          <Flex direction="column" gap="3">
            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Status
              </Text>
              <Select.Root 
                value={projectUpdateForm.status} 
                onValueChange={(value) => setProjectUpdateForm(prev => ({ ...prev, status: value }))}
              >
                <Select.Trigger />
                <Select.Content>
                  <Select.Item value="Planning">Planning</Select.Item>
                  <Select.Item value="In Progress">In Progress</Select.Item>
                  <Select.Item value="On Hold">On Hold</Select.Item>
                  <Select.Item value="Completed">Completed</Select.Item>
                  <Select.Item value="Cancelled">Cancelled</Select.Item>
                </Select.Content>
              </Select.Root>
            </Box>
          </Flex>

          <Flex gap="3" mt="6" justify="end">
            <Dialog.Close>
              <Button variant="soft" color="gray">
                Cancel
              </Button>
            </Dialog.Close>
            <Button type="submit" disabled={projectUpdating}>
              {projectUpdating ? 'Updating...' : 'Update Project'}
            </Button>
          </Flex>
        </form>
      </Dialog.Content>
    </Dialog.Root>

    {/* Time Logging Dialog */}
    <Dialog.Root open={showTimeLog} onOpenChange={setShowTimeLog}>
      <Dialog.Content style={{ maxWidth: 500 }}>
        <Dialog.Title>Log Time</Dialog.Title>
        <Dialog.Description>
          Log time spent working on a task
        </Dialog.Description>

        <form onSubmit={handleLogTime}>
          <Flex direction="column" gap="4" mt="4">
            <Box>
              <Text as="label" size="2" weight="medium" mb="1" style={{ display: 'block' }}>
                Task *
              </Text>
              <Select.Root
                value={timeLogForm.task}
                onValueChange={(value) => setTimeLogForm(prev => ({ ...prev, task: value }))}
              >
                <Select.Trigger placeholder="Select a task" />
                <Select.Content>
                  {tasks?.message?.map((task) => (
                    <Select.Item key={task.name} value={task.name}>
                      {task.task_title}
                    </Select.Item>
                  ))}
                </Select.Content>
              </Select.Root>
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1" style={{ display: 'block' }}>
                Hours *
              </Text>
              <TextField.Root
                type="number"
                step="0.25"
                min="0.25"
                max="24"
                placeholder="2.5"
                value={timeLogForm.hours}
                onChange={(e) => setTimeLogForm(prev => ({ ...prev, hours: e.target.value }))}
              />
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1" style={{ display: 'block' }}>
                Date
              </Text>
              <TextField.Root
                type="date"
                value={timeLogForm.date}
                onChange={(e) => setTimeLogForm(prev => ({ ...prev, date: e.target.value }))}
              />
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1" style={{ display: 'block' }}>
                Description
              </Text>
              <TextArea
                placeholder="What did you work on?"
                value={timeLogForm.description}
                onChange={(e) => setTimeLogForm(prev => ({ ...prev, description: e.target.value }))}
              />
            </Box>
          </Flex>

          <Flex gap="3" mt="6" justify="end">
            <Dialog.Close>
              <Button variant="soft" color="gray">
                Cancel
              </Button>
            </Dialog.Close>
            <Button type="submit" disabled={timeLogging}>
              {timeLogging ? 'Logging...' : 'Log Time'}
            </Button>
          </Flex>
        </form>
      </Dialog.Content>
    </Dialog.Root>
  </>
  )
}