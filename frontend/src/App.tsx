import { useState, useEffect } from 'react'
import './App.css'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { Users, Award, BookOpen, Shield, AlertTriangle, CheckCircle, Clock, XCircle } from 'lucide-react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

interface Worker {
  id?: number
  name: string
  email: string
  phone: string
  position: string
  hire_date: string
  status: string
}

interface Certification {
  id?: number
  worker_id: number
  type: string
  issue_date: string
  expiry_date: string
  issuing_authority: string
  certificate_number: string
  status: string
}

interface Training {
  id?: number
  worker_id: number
  title: string
  description: string
  scheduled_date: string
  completion_date?: string
  duration_hours: number
  trainer_name: string
  status: string
}

interface HealthSafety {
  id?: number
  worker_id: number
  inspection_date: string
  type: string
  findings: string
  corrective_actions?: string
  follow_up_date?: string
  status: string
}

interface DashboardStats {
  total_workers: number
  active_workers: number
  total_certifications: number
  active_certifications: number
  expiring_soon: number
  expired_certifications: number
  pending_trainings: number
  completed_trainings: number
  compliance_issues: number
}

function App() {
  const [workers, setWorkers] = useState<Worker[]>([])
  const [certifications, setCertifications] = useState<Certification[]>([])
  const [trainings, setTrainings] = useState<Training[]>([])
  const [healthSafety, setHealthSafety] = useState<HealthSafety[]>([])
  const [stats, setStats] = useState<DashboardStats | null>(null)

  const [workerForm, setWorkerForm] = useState<Worker>({
    name: '',
    email: '',
    phone: '',
    position: '',
    hire_date: new Date().toISOString().split('T')[0],
    status: 'active'
  })

  const [certForm, setCertForm] = useState<Certification>({
    worker_id: 0,
    type: 'food_handler',
    issue_date: new Date().toISOString().split('T')[0],
    expiry_date: new Date(new Date().setFullYear(new Date().getFullYear() + 2)).toISOString().split('T')[0],
    issuing_authority: '',
    certificate_number: '',
    status: 'active'
  })

  const [trainingForm, setTrainingForm] = useState<Training>({
    worker_id: 0,
    title: '',
    description: '',
    scheduled_date: new Date().toISOString().split('T')[0],
    duration_hours: 0,
    trainer_name: '',
    status: 'scheduled'
  })

  const fetchData = async () => {
    try {
      const [workersRes, certsRes, trainingsRes, healthRes, statsRes] = await Promise.all([
        fetch(`${API_URL}/workers`),
        fetch(`${API_URL}/certifications`),
        fetch(`${API_URL}/trainings`),
        fetch(`${API_URL}/health-safety`),
        fetch(`${API_URL}/dashboard/stats`)
      ])

      setWorkers(await workersRes.json())
      setCertifications(await certsRes.json())
      setTrainings(await trainingsRes.json())
      setHealthSafety(await healthRes.json())
      setStats(await statsRes.json())
    } catch (error) {
      console.error('Error fetching data:', error)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const createWorker = async () => {
    try {
      const response = await fetch(`${API_URL}/workers`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(workerForm)
      })
      if (response.ok) {
        await fetchData()
        setWorkerForm({
          name: '',
          email: '',
          phone: '',
          position: '',
          hire_date: new Date().toISOString().split('T')[0],
          status: 'active'
        })
      }
    } catch (error) {
      console.error('Error creating worker:', error)
    }
  }

  const createCertification = async () => {
    try {
      const response = await fetch(`${API_URL}/certifications`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(certForm)
      })
      if (response.ok) {
        await fetchData()
        setCertForm({
          worker_id: 0,
          type: 'food_handler',
          issue_date: new Date().toISOString().split('T')[0],
          expiry_date: new Date(new Date().setFullYear(new Date().getFullYear() + 2)).toISOString().split('T')[0],
          issuing_authority: '',
          certificate_number: '',
          status: 'active'
        })
      }
    } catch (error) {
      console.error('Error creating certification:', error)
    }
  }

  const createTraining = async () => {
    try {
      const response = await fetch(`${API_URL}/trainings`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(trainingForm)
      })
      if (response.ok) {
        await fetchData()
        setTrainingForm({
          worker_id: 0,
          title: '',
          description: '',
          scheduled_date: new Date().toISOString().split('T')[0],
          duration_hours: 0,
          trainer_name: '',
          status: 'scheduled'
        })
      }
    } catch (error) {
      console.error('Error creating training:', error)
    }
  }

  const getStatusBadge = (status: string) => {
    const variants: { [key: string]: { variant: "default" | "secondary" | "destructive" | "outline", icon: React.ComponentType<{ className?: string }> | null } } = {
      active: { variant: "default", icon: CheckCircle },
      expired: { variant: "destructive", icon: XCircle },
      expiring_soon: { variant: "outline", icon: AlertTriangle },
      scheduled: { variant: "outline", icon: Clock },
      completed: { variant: "default", icon: CheckCircle },
      compliant: { variant: "default", icon: CheckCircle },
      non_compliant: { variant: "destructive", icon: XCircle },
      pending: { variant: "outline", icon: Clock }
    }
    const config = variants[status] || { variant: "secondary" as const, icon: null }
    const Icon = config.icon
    return (
      <Badge variant={config.variant} className="flex items-center gap-1 w-fit">
        {Icon && <Icon className="w-3 h-3" />}
        {status.replace('_', ' ').toUpperCase()}
      </Badge>
    )
  }

  const getWorkerCerts = (workerId: number) => {
    return certifications.filter(c => c.worker_id === workerId)
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-gradient-to-r from-blue-600 to-blue-800 text-white shadow-lg">
        <div className="container mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold flex items-center gap-2">
            <Shield className="w-8 h-8" />
            UAE Food Safety Compliance Manager
          </h1>
          <p className="text-blue-100 mt-1">Certifications, Training & Health Safety Management</p>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Total Workers</CardTitle>
                <Users className="w-4 h-4 text-gray-500" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.total_workers}</div>
                <p className="text-xs text-gray-500">{stats.active_workers} active</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Certifications</CardTitle>
                <Award className="w-4 h-4 text-gray-500" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.active_certifications}</div>
                <p className="text-xs text-red-500">{stats.expired_certifications} expired, {stats.expiring_soon} expiring soon</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Trainings</CardTitle>
                <BookOpen className="w-4 h-4 text-gray-500" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stats.pending_trainings}</div>
                <p className="text-xs text-gray-500">{stats.completed_trainings} completed</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Compliance Issues</CardTitle>
                <AlertTriangle className="w-4 h-4 text-gray-500" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-red-600">{stats.compliance_issues}</div>
                <p className="text-xs text-gray-500">Require attention</p>
              </CardContent>
            </Card>
          </div>
        )}

        <Tabs defaultValue="workers" className="space-y-4">
          <TabsList>
            <TabsTrigger value="workers">Workers</TabsTrigger>
            <TabsTrigger value="certifications">Certifications</TabsTrigger>
            <TabsTrigger value="trainings">Trainings</TabsTrigger>
            <TabsTrigger value="health-safety">Health & Safety</TabsTrigger>
          </TabsList>

          <TabsContent value="workers" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Add New Worker</CardTitle>
                <CardDescription>Register a new food & beverage worker</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="name">Full Name</Label>
                    <Input
                      id="name"
                      value={workerForm.name}
                      onChange={(e) => setWorkerForm({ ...workerForm, name: e.target.value })}
                      placeholder="Ahmed Al-Mansouri"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="email">Email</Label>
                    <Input
                      id="email"
                      type="email"
                      value={workerForm.email}
                      onChange={(e) => setWorkerForm({ ...workerForm, email: e.target.value })}
                      placeholder="ahmed@example.com"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="phone">Phone</Label>
                    <Input
                      id="phone"
                      value={workerForm.phone}
                      onChange={(e) => setWorkerForm({ ...workerForm, phone: e.target.value })}
                      placeholder="+971501234567"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="position">Position</Label>
                    <Input
                      id="position"
                      value={workerForm.position}
                      onChange={(e) => setWorkerForm({ ...workerForm, position: e.target.value })}
                      placeholder="Head Chef"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="hire_date">Hire Date</Label>
                    <Input
                      id="hire_date"
                      type="date"
                      value={workerForm.hire_date}
                      onChange={(e) => setWorkerForm({ ...workerForm, hire_date: e.target.value })}
                    />
                  </div>
                </div>
                <Button onClick={createWorker} className="mt-4">Add Worker</Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>All Workers</CardTitle>
                <CardDescription>View and manage worker records</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Name</TableHead>
                      <TableHead>Position</TableHead>
                      <TableHead>Email</TableHead>
                      <TableHead>Phone</TableHead>
                      <TableHead>Hire Date</TableHead>
                      <TableHead>Certifications</TableHead>
                      <TableHead>Status</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {workers.map((worker) => (
                      <TableRow key={worker.id}>
                        <TableCell className="font-medium">{worker.name}</TableCell>
                        <TableCell>{worker.position}</TableCell>
                        <TableCell>{worker.email}</TableCell>
                        <TableCell>{worker.phone}</TableCell>
                        <TableCell>{worker.hire_date}</TableCell>
                        <TableCell>{getWorkerCerts(worker.id!).length}</TableCell>
                        <TableCell>{getStatusBadge(worker.status)}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="certifications" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Add New Certification</CardTitle>
                <CardDescription>Issue a new certification to a worker</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="cert_worker">Worker</Label>
                    <Select
                      value={certForm.worker_id?.toString()}
                      onValueChange={(value) => setCertForm({ ...certForm, worker_id: parseInt(value) })}
                    >
                      <SelectTrigger id="cert_worker">
                        <SelectValue placeholder="Select worker" />
                      </SelectTrigger>
                      <SelectContent>
                        {workers.map((w) => (
                          <SelectItem key={w.id} value={w.id!.toString()}>
                            {w.name} - {w.position}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="cert_type">Certification Type</Label>
                    <Select
                      value={certForm.type}
                      onValueChange={(value) => setCertForm({ ...certForm, type: value })}
                    >
                      <SelectTrigger id="cert_type">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="food_handler">Food Handler</SelectItem>
                        <SelectItem value="allergen_awareness">Allergen Awareness</SelectItem>
                        <SelectItem value="haccp">HACCP</SelectItem>
                        <SelectItem value="fire_safety">Fire Safety</SelectItem>
                        <SelectItem value="first_aid">First Aid</SelectItem>
                        <SelectItem value="health_screening">Health Screening</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="issue_date">Issue Date</Label>
                    <Input
                      id="issue_date"
                      type="date"
                      value={certForm.issue_date}
                      onChange={(e) => setCertForm({ ...certForm, issue_date: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="expiry_date">Expiry Date</Label>
                    <Input
                      id="expiry_date"
                      type="date"
                      value={certForm.expiry_date}
                      onChange={(e) => setCertForm({ ...certForm, expiry_date: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="issuing_authority">Issuing Authority</Label>
                    <Input
                      id="issuing_authority"
                      value={certForm.issuing_authority}
                      onChange={(e) => setCertForm({ ...certForm, issuing_authority: e.target.value })}
                      placeholder="Dubai Municipality"
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="cert_number">Certificate Number</Label>
                    <Input
                      id="cert_number"
                      value={certForm.certificate_number}
                      onChange={(e) => setCertForm({ ...certForm, certificate_number: e.target.value })}
                      placeholder="FH-2024-001234"
                    />
                  </div>
                </div>
                <Button onClick={createCertification} className="mt-4">Issue Certification</Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>All Certifications</CardTitle>
                <CardDescription>View and manage certifications</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Worker</TableHead>
                      <TableHead>Type</TableHead>
                      <TableHead>Certificate Number</TableHead>
                      <TableHead>Issuing Authority</TableHead>
                      <TableHead>Issue Date</TableHead>
                      <TableHead>Expiry Date</TableHead>
                      <TableHead>Status</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {certifications.map((cert) => {
                      const worker = workers.find(w => w.id === cert.worker_id)
                      return (
                        <TableRow key={cert.id}>
                          <TableCell className="font-medium">{worker?.name}</TableCell>
                          <TableCell>{cert.type.replace('_', ' ').toUpperCase()}</TableCell>
                          <TableCell>{cert.certificate_number}</TableCell>
                          <TableCell>{cert.issuing_authority}</TableCell>
                          <TableCell>{cert.issue_date}</TableCell>
                          <TableCell>{cert.expiry_date}</TableCell>
                          <TableCell>{getStatusBadge(cert.status)}</TableCell>
                        </TableRow>
                      )
                    })}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="trainings" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Schedule New Training</CardTitle>
                <CardDescription>Schedule training session for workers</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="training_worker">Worker</Label>
                    <Select
                      value={trainingForm.worker_id?.toString()}
                      onValueChange={(value) => setTrainingForm({ ...trainingForm, worker_id: parseInt(value) })}
                    >
                      <SelectTrigger id="training_worker">
                        <SelectValue placeholder="Select worker" />
                      </SelectTrigger>
                      <SelectContent>
                        {workers.map((w) => (
                          <SelectItem key={w.id} value={w.id!.toString()}>
                            {w.name} - {w.position}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="training_title">Training Title</Label>
                    <Input
                      id="training_title"
                      value={trainingForm.title}
                      onChange={(e) => setTrainingForm({ ...trainingForm, title: e.target.value })}
                      placeholder="Food Safety Basics"
                    />
                  </div>
                  <div className="space-y-2 md:col-span-2">
                    <Label htmlFor="training_desc">Description</Label>
                    <Textarea
                      id="training_desc"
                      value={trainingForm.description}
                      onChange={(e) => setTrainingForm({ ...trainingForm, description: e.target.value })}
                      placeholder="Training description..."
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="scheduled_date">Scheduled Date</Label>
                    <Input
                      id="scheduled_date"
                      type="date"
                      value={trainingForm.scheduled_date}
                      onChange={(e) => setTrainingForm({ ...trainingForm, scheduled_date: e.target.value })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="duration">Duration (hours)</Label>
                    <Input
                      id="duration"
                      type="number"
                      value={trainingForm.duration_hours}
                      onChange={(e) => setTrainingForm({ ...trainingForm, duration_hours: parseFloat(e.target.value) })}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="trainer">Trainer Name</Label>
                    <Input
                      id="trainer"
                      value={trainingForm.trainer_name}
                      onChange={(e) => setTrainingForm({ ...trainingForm, trainer_name: e.target.value })}
                      placeholder="Dr. Sarah Ahmed"
                    />
                  </div>
                </div>
                <Button onClick={createTraining} className="mt-4">Schedule Training</Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>All Trainings</CardTitle>
                <CardDescription>View and manage training sessions</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Worker</TableHead>
                      <TableHead>Title</TableHead>
                      <TableHead>Trainer</TableHead>
                      <TableHead>Scheduled Date</TableHead>
                      <TableHead>Duration</TableHead>
                      <TableHead>Status</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {trainings.map((training) => {
                      const worker = workers.find(w => w.id === training.worker_id)
                      return (
                        <TableRow key={training.id}>
                          <TableCell className="font-medium">{worker?.name}</TableCell>
                          <TableCell>{training.title}</TableCell>
                          <TableCell>{training.trainer_name}</TableCell>
                          <TableCell>{training.scheduled_date}</TableCell>
                          <TableCell>{training.duration_hours}h</TableCell>
                          <TableCell>{getStatusBadge(training.status)}</TableCell>
                        </TableRow>
                      )
                    })}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="health-safety" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Health & Safety Records</CardTitle>
                <CardDescription>View all health and safety inspection records</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Worker</TableHead>
                      <TableHead>Inspection Date</TableHead>
                      <TableHead>Type</TableHead>
                      <TableHead>Findings</TableHead>
                      <TableHead>Status</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {healthSafety.length === 0 ? (
                      <TableRow>
                        <TableCell colSpan={5} className="text-center text-gray-500">
                          No health & safety records found
                        </TableCell>
                      </TableRow>
                    ) : (
                      healthSafety.map((record) => {
                        const worker = workers.find(w => w.id === record.worker_id)
                        return (
                          <TableRow key={record.id}>
                            <TableCell className="font-medium">{worker?.name}</TableCell>
                            <TableCell>{record.inspection_date}</TableCell>
                            <TableCell>{record.type}</TableCell>
                            <TableCell className="max-w-xs truncate">{record.findings}</TableCell>
                            <TableCell>{getStatusBadge(record.status)}</TableCell>
                          </TableRow>
                        )
                      })
                    )}
                  </TableBody>
                </Table>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  )
}

export default App
