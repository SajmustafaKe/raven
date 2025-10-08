import { useFrappeCreateDoc, useFrappeGetCall } from 'frappe-react-sdk'
import { Box, Button, Dialog, Flex, Grid, Text, TextField, TextArea, Select, Badge, Checkbox, ScrollArea } from '@radix-ui/themes'
import { useState, useEffect } from 'react'
import { BiPlus, BiX, BiUser } from 'react-icons/bi'
import { toast } from 'sonner'

interface CreateProjectDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
}

export const CreateProjectDialog = ({ open, onOpenChange }: CreateProjectDialogProps) => {
  const [formData, setFormData] = useState({
    project_title: '',
    description: '',
    start_date: '',
    end_date: '',
    priority: 'Medium',
    department: '',
    channel: ''
  })

  const [selectedMembers, setSelectedMembers] = useState<string[]>([])

  const { data: channels } = useFrappeGetCall('raven.api.get_channels', {
    fields: ['name', 'channel_name', 'type']
  })

  const { data: channelMembers, isLoading: membersLoading } = useFrappeGetCall<{
    message: Record<string, {
      name: string
      full_name: string
      user_image: string
      first_name: string
    }>
  }>('raven.api.get_channel_members', {
    channel_id: formData.channel
  }, {
    enabled: !!formData.channel
  })

  const { createDoc, loading } = useFrappeCreateDoc()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    try {
      const projectData: any = {
        project_title: formData.project_title,
        description: formData.description,
        priority: formData.priority,
        status: 'Planning'
      }

      // Only add optional fields if they have values
      if (formData.start_date) projectData.start_date = formData.start_date
      if (formData.end_date) projectData.end_date = formData.end_date
      if (formData.department) projectData.department = formData.department
      if (formData.channel) projectData.channel = formData.channel

      // Add team members if selected
      if (selectedMembers.length > 0) {
        projectData.team_members = selectedMembers.map(user => ({
          user: user,
          role: 'Contributor',
          allocation_percentage: 100
        }))
      }

      await createDoc('Raven Project', projectData)

      toast.success('Project created successfully!')
      onOpenChange(false)
      setFormData({
        project_title: '',
        description: '',
        start_date: '',
        end_date: '',
        priority: 'Medium',
        department: '',
        channel: ''
      })
      setSelectedMembers([])
      setSelectedMembers([])
    } catch (error: any) {
      console.error('Error creating project:', error)
      toast.error(`Failed to create project: ${error?.message || error?.error || 'Unknown error'}`)
    }
  }

  const handleChange = (field: string, value: string) => {
    setFormData(prev => ({ ...prev, [field]: value }))
  }

  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Content style={{ maxWidth: 500 }}>
        <Dialog.Title>Create New Project</Dialog.Title>
        <Dialog.Description>
          Create a new project to organize tasks and collaborate with your team.
        </Dialog.Description>

        <form onSubmit={handleSubmit}>
          <Flex direction="column" gap="4" mt="4">
            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Project Title *
              </Text>
              <TextField.Root
                placeholder="Enter project title"
                value={formData.project_title}
                onChange={(e) => handleChange('project_title', e.target.value)}
                required
              />
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Description
              </Text>
              <TextArea
                placeholder="Describe the project goals and scope"
                value={formData.description}
                onChange={(e) => handleChange('description', e.target.value)}
                rows={3}
              />
            </Box>

            <Grid columns="2" gap="3">
              <Box>
                <Text as="label" size="2" weight="medium" mb="1">
                  Start Date
                </Text>
                <TextField.Root
                  type="date"
                  value={formData.start_date}
                  onChange={(e) => handleChange('start_date', e.target.value)}
                />
              </Box>

              <Box>
                <Text as="label" size="2" weight="medium" mb="1">
                  End Date
                </Text>
                <TextField.Root
                  type="date"
                  value={formData.end_date}
                  onChange={(e) => handleChange('end_date', e.target.value)}
                />
              </Box>
            </Grid>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Priority
              </Text>
              <Select.Root value={formData.priority} onValueChange={(value) => handleChange('priority', value)}>
                <Select.Trigger />
                <Select.Content>
                  <Select.Item value="Low">Low</Select.Item>
                  <Select.Item value="Medium">Medium</Select.Item>
                  <Select.Item value="High">High</Select.Item>
                  <Select.Item value="Critical">Critical</Select.Item>
                </Select.Content>
              </Select.Root>
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Department
              </Text>
              <Select.Root value={formData.department} onValueChange={(value) => handleChange('department', value)}>
                <Select.Trigger placeholder="Select department" />
                <Select.Content>
                  <Select.Item value="Engineering">Engineering</Select.Item>
                  <Select.Item value="Marketing">Marketing</Select.Item>
                  <Select.Item value="Sales">Sales</Select.Item>
                  <Select.Item value="Human Resources">Human Resources</Select.Item>
                  <Select.Item value="Finance">Finance</Select.Item>
                  <Select.Item value="Operations">Operations</Select.Item>
                  <Select.Item value="Product">Product</Select.Item>
                  <Select.Item value="Design">Design</Select.Item>
                  <Select.Item value="Customer Support">Customer Support</Select.Item>
                  <Select.Item value="Research & Development">Research & Development</Select.Item>
                </Select.Content>
              </Select.Root>
            </Box>

            <Box>
              <Text as="label" size="2" weight="medium" mb="1">
                Raven Channel
              </Text>
              <Select.Root value={formData.channel} onValueChange={(value) => {
                handleChange('channel', value)
                setSelectedMembers([]) // Reset selected members when channel changes
              }}>
                <Select.Trigger placeholder="Link to Raven channel" />
                <Select.Content>
                  {channels?.message?.map((channel: any) => (
                    <Select.Item key={channel.name} value={channel.name}>
                      {channel.channel_name}
                    </Select.Item>
                  ))}
                </Select.Content>
              </Select.Root>
            </Box>

            {/* Team Members Selection */}
            {formData.channel && (
              <Box>
                <Text as="label" size="2" weight="medium" mb="2">
                  Team Members from Channel
                </Text>
                {membersLoading ? (
                  <Text size="2" color="gray">Loading channel members...</Text>
                ) : channelMembers?.message ? (
                  <ScrollArea style={{ height: 200 }}>
                    <Flex direction="column" gap="2">
                      {Object.values(channelMembers.message).map((member: any) => (
                        <Flex key={member.name} align="center" gap="2">
                          <Checkbox
                            checked={selectedMembers.includes(member.name)}
                            onCheckedChange={(checked) => {
                              if (checked) {
                                setSelectedMembers(prev => [...prev, member.name])
                              } else {
                                setSelectedMembers(prev => prev.filter(m => m !== member.name))
                              }
                            }}
                          />
                          <Flex align="center" gap="2">
                            {member.user_image ? (
                              <img
                                src={member.user_image}
                                alt={member.full_name}
                                className="w-6 h-6 rounded-full"
                              />
                            ) : (
                              <BiUser size={16} className="text-gray-400" />
                            )}
                            <Box>
                              <Text size="2" weight="medium">{member.full_name}</Text>
                              <Text size="1" color="gray">@{member.name}</Text>
                            </Box>
                          </Flex>
                        </Flex>
                      ))}
                    </Flex>
                  </ScrollArea>
                ) : (
                  <Text size="2" color="gray">No members found in this channel</Text>
                )}
                {selectedMembers.length > 0 && (
                  <Text size="1" color="gray" mt="2">
                    {selectedMembers.length} member{selectedMembers.length !== 1 ? 's' : ''} selected
                  </Text>
                )}
              </Box>
            )}
          </Flex>

          <Flex gap="3" mt="6" justify="end">
            <Dialog.Close>
              <Button variant="soft" color="gray">
                Cancel
              </Button>
            </Dialog.Close>
            <Button type="submit" disabled={loading}>
              {loading ? 'Creating...' : 'Create Project'}
            </Button>
          </Flex>
        </form>
      </Dialog.Content>
    </Dialog.Root>
  )
}