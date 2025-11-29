import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { auth } from '../services/api';
import { useNavigate } from 'react-router-dom';
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { toast } from "sonner"

const Auth = () => {
  const navigate = useNavigate();
  const [mode, setMode] = useState('login'); // login or register

  // Forms
  const { register: regCitizen, handleSubmit: handleCitizen, formState: { errors: errCitizen } } = useForm();
  const { register: regAdmin, handleSubmit: handleAdmin, formState: { errors: errAdmin } } = useForm();
  const { register: regRegister, handleSubmit: handleRegister, setValue: setRegValue } = useForm();

  const onLoginCitizen = async (data) => {
    try {
      const res = await auth.loginCitizen(data);
      localStorage.setItem('token', res.data.access_token);
      localStorage.setItem('role', 'citizen');
      localStorage.setItem('user', JSON.stringify(res.data));
      toast.success("Welcome back, Citizen!");
      navigate('/dashboard');
    } catch (e) {
      toast.error("Login failed. Check credentials.");
    }
  };

  const onLoginAdmin = async (data) => {
    try {
      const res = await auth.loginAdmin(data);
      localStorage.setItem('token', res.data.access_token);
      localStorage.setItem('role', 'admin');
      localStorage.setItem('user', JSON.stringify(res.data));
      toast.success(`Welcome back, ${res.data.department} Admin!`);
      navigate('/dashboard');
    } catch (e) {
      toast.error("Login failed. Check credentials.");
    }
  };

  const onRegister = async (data) => {
    try {
      const payload = { ...data };
      if(payload.role === 'admin') {
        // Ensure dept and team are set
        if(!payload.department || !payload.team) {
            toast.error("Department and Team required for Admin");
            return;
        }
      }
      const res = await auth.register(payload);
      localStorage.setItem('token', res.data.access_token);
      localStorage.setItem('role', res.data.role);
      localStorage.setItem('user', JSON.stringify(res.data));
      toast.success("Registration successful!");
      navigate('/dashboard');
    } catch (e) {
      toast.error("Registration failed. Username might be taken.");
    }
  };

  if (mode === 'register') {
    return (
      <div className="flex justify-center items-center min-h-screen bg-slate-50">
        <Card className="w-[400px]">
          <CardHeader>
            <CardTitle>Register</CardTitle>
            <CardDescription>Join the Smart City Platform</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleRegister(onRegister)} className="space-y-4">
              <div className="space-y-2">
                <Label>Username</Label>
                <Input {...regRegister("username", { required: true })} placeholder="johndoe" />
              </div>
              <div className="space-y-2">
                <Label>Password</Label>
                <Input type="password" {...regRegister("password", { required: true })} />
              </div>
              <div className="space-y-2">
                  <Label>Email (Optional for Citizen)</Label>
                  <Input type="email" {...regRegister("email")} placeholder="john@example.com" />
              </div>
              
              <div className="space-y-2">
                  <Label>Role</Label>
                  <Select onValueChange={(val) => setRegValue("role", val)} defaultValue="citizen">
                    <SelectTrigger>
                        <SelectValue placeholder="Select Role" />
                    </SelectTrigger>
                    <SelectContent>
                        <SelectItem value="citizen">Citizen</SelectItem>
                        <SelectItem value="admin">Department Admin</SelectItem>
                    </SelectContent>
                  </Select>
              </div>

               {/* Conditional Fields for Admin */}
               {/* Note: In a real app, we'd watch the role value. For simplicity, showing all or relying on user to fill if admin */}
               <div className="p-4 bg-slate-100 rounded text-sm text-slate-600">
                   If Admin, please fill Department & Team:
               </div>
               <div className="space-y-2">
                  <Label>Department</Label>
                  <Select onValueChange={(val) => setRegValue("department", val)}>
                    <SelectTrigger>
                        <SelectValue placeholder="Select Dept" />
                    </SelectTrigger>
                    <SelectContent>
                        <SelectItem value="Road">Road</SelectItem>
                        <SelectItem value="Electrical">Electrical</SelectItem>
                        <SelectItem value="Sanitation">Sanitation</SelectItem>
                        <SelectItem value="Drainage">Drainage</SelectItem>
                    </SelectContent>
                  </Select>
              </div>
              <div className="space-y-2">
                <Label>Team Name</Label>
                 <Input {...regRegister("team")} placeholder="e.g. Asphalt Team" />
              </div>

              <Button type="submit" className="w-full">Register</Button>
            </form>
          </CardContent>
          <CardFooter>
            <Button variant="link" onClick={() => setMode('login')}>Already have an account? Login</Button>
          </CardFooter>
        </Card>
      </div>
    );
  }

  return (
    <div className="flex justify-center items-center min-h-screen bg-slate-50 p-4">
      <Tabs defaultValue="citizen" className="w-[400px]">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="citizen">Citizen Login</TabsTrigger>
          <TabsTrigger value="admin">Admin Login</TabsTrigger>
        </TabsList>
        
        <TabsContent value="citizen">
          <Card>
            <CardHeader>
              <CardTitle>Citizen Portal</CardTitle>
              <CardDescription>Report issues in your neighborhood.</CardDescription>
            </CardHeader>
            <CardContent>
               <form onSubmit={handleCitizen(onLoginCitizen)} className="space-y-4">
                  <div className="space-y-2">
                    <Label>Username</Label>
                    <Input {...regCitizen("username", { required: true })} placeholder="Enter username" />
                  </div>
                  <div className="space-y-2">
                    <Label>Password</Label>
                    <Input type="password" {...regCitizen("password", { required: true })} />
                  </div>
                  <Button type="submit" className="w-full">Login</Button>
               </form>
            </CardContent>
             <CardFooter>
                <Button variant="link" onClick={() => setMode('register')}>Need an account? Register</Button>
             </CardFooter>
          </Card>
        </TabsContent>

        <TabsContent value="admin">
          <Card>
            <CardHeader>
              <CardTitle>Department Portal</CardTitle>
              <CardDescription>Manage municipal tasks.</CardDescription>
            </CardHeader>
            <CardContent>
               <form onSubmit={handleAdmin(onLoginAdmin)} className="space-y-4">
                  <div className="space-y-2">
                    <Label>Email</Label>
                    <Input type="email" {...regAdmin("email", { required: true })} placeholder="admin@dept.gov" />
                  </div>
                  <div className="space-y-2">
                    <Label>Password</Label>
                    <Input type="password" {...regAdmin("password", { required: true })} />
                  </div>
                  <Button type="submit" className="w-full">Login</Button>
               </form>
            </CardContent>
            <CardFooter>
                <Button variant="link" onClick={() => setMode('register')}>Need an account? Register</Button>
             </CardFooter>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default Auth;
