import React, { useEffect, useState } from 'react';
import { complaints } from '../services/api';
import ComplaintForm from './ComplaintForm';
import Chatbot from './Chatbot';
import Navbar from './Navbar';
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { toast } from "sonner"
import { RefreshCw } from "lucide-react"

const Dashboard = () => {
  const [items, setItems] = useState([]);
  const [role, setRole] = useState(localStorage.getItem('role') || 'citizen');
  const [loading, setLoading] = useState(true);
  const [refreshKey, setRefreshKey] = useState(0);

  useEffect(() => {
    const r = localStorage.getItem('role');
    setRole(r);
    fetchComplaints();
  }, [refreshKey]);

  const fetchComplaints = async () => {
    setLoading(true);
    try {
      const res = await complaints.list();
      setItems(res.data);
    } catch (e) {
      toast.error("Failed to load complaints");
    } finally {
      setLoading(false);
    }
  };

  const handleStatusUpdate = async (id, newStatus) => {
    try {
        await complaints.update(id, { status: newStatus });
        toast.success("Status updated!");
        fetchComplaints();
    } catch(e) {
        toast.error("Update failed");
    }
  }

  const getPriorityColor = (p) => {
    if(p === 'high') return 'bg-red-500';
    if(p === 'medium') return 'bg-yellow-500';
    return 'bg-green-500';
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar role={role} />
      
      <main className="container mx-auto p-4 py-8">
        <div className="flex justify-between items-center mb-6">
            <h1 className="text-3xl font-bold text-slate-900">
                {role === 'citizen' ? 'My Complaints' : 'Department Dashboard'}
            </h1>
            <Button variant="outline" size="icon" onClick={fetchComplaints}>
                <RefreshCw className="h-4 w-4" />
            </Button>
        </div>

        {role === 'citizen' && (
             <Tabs defaultValue="list" className="mb-8">
                <TabsList>
                    <TabsTrigger value="list">View Complaints</TabsTrigger>
                    <TabsTrigger value="new">New Complaint</TabsTrigger>
                </TabsList>
                <TabsContent value="list">
                    {/* List is below */}
                </TabsContent>
                <TabsContent value="new">
                    <ComplaintForm onSuccess={() => {
                        setRefreshKey(prev => prev + 1);
                        document.querySelector('[data-state="active"]').click(); // Hacky switch back to list
                    }} />
                </TabsContent>
             </Tabs>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {loading ? <p>Loading...</p> : items.length === 0 ? <p>No complaints found.</p> : items.map((item) => (
                <Card key={item.id} className="overflow-hidden">
                    <div className="h-2 bg-slate-100">
                        <div className={`h-full ${getPriorityColor(item.priority)}`} style={{width: '100%'}}></div>
                    </div>
                    <CardHeader>
                        <div className="flex justify-between items-start">
                            <Badge variant="outline">{item.department}</Badge>
                            <Badge className={getPriorityColor(item.priority)}>{item.priority}</Badge>
                        </div>
                        <CardTitle className="mt-2 text-lg">{item.issue_category || "Issue Report"}</CardTitle>
                        <CardDescription>{new Date(item.created_at).toLocaleDateString()}</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <p className="text-sm text-slate-600 mb-4">{item.description}</p>
                        <div className="text-xs text-slate-500 space-y-1">
                            <p><strong>Location:</strong> {item.location || 'N/A'}</p>
                            <p><strong>Team:</strong> {item.team}</p>
                            <p><strong>Status:</strong> <span className="font-semibold text-blue-600">{item.status}</span></p>
                            <p><strong>Deadline:</strong> {item.deadline ? new Date(item.deadline).toLocaleDateString() : 'N/A'}</p>
                        </div>
                    </CardContent>
                    {role === 'admin' && (
                        <CardFooter className="bg-slate-50 flex gap-2">
                            {item.status !== 'Fixed' && (
                                <Button size="sm" className="w-full bg-green-600 hover:bg-green-700" onClick={() => handleStatusUpdate(item.id, 'Fixed')}>
                                    Mark Fixed
                                </Button>
                            )}
                             {item.status === 'Submitted' && (
                                <Button size="sm" variant="secondary" className="w-full" onClick={() => handleStatusUpdate(item.id, 'In Progress')}>
                                    Start Work
                                </Button>
                            )}
                        </CardFooter>
                    )}
                </Card>
            ))}
        </div>
      </main>

      <Chatbot />
    </div>
  );
};

export default Dashboard;
