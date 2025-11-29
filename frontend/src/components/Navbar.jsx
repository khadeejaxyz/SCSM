import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from "@/components/ui/button"

const Navbar = ({ role }) => {
  const navigate = useNavigate();
  const user = JSON.parse(localStorage.getItem('user') || '{}');

  const handleLogout = () => {
    localStorage.clear();
    navigate('/');
  };

  return (
    <nav className="bg-white border-b border-slate-200 px-4 py-3">
      <div className="container mx-auto flex justify-between items-center">
        <div className="flex items-center gap-2">
            <div className="bg-blue-600 text-white p-1 rounded font-bold text-xl">SM</div>
            <span className="font-semibold text-lg text-slate-800">SmartCity<span className="text-blue-600">360</span></span>
        </div>
        
        <div className="flex items-center gap-4">
            <span className="text-sm text-slate-600 hidden md:inline">
                Signed in as <strong>{user.username}</strong> ({role})
            </span>
            <Button variant="ghost" onClick={handleLogout} className="text-red-600 hover:text-red-700 hover:bg-red-50">
                Logout
            </Button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
