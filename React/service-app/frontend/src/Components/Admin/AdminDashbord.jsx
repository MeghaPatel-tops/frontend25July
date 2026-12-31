import React, { useState } from 'react'
import { Route,Routes } from 'react-router-dom';
import AdminAside from './AdminAside';
import AdminHome from './AdminHome';
import AdminProviderIndex from './AdminProviderIndex';

function AdminDashbord() {
 const [activePage, setActivePage] = useState("Dashboard");
 
   const stats = [
     {
       title: "Total Customers",
       value: "1,248",
       growth: "+12.5%",
       icon: "👥",
       color: "bg-blue-100 text-blue-600",
     },
     {
       title: "Total Providers",
       value: "86",
       growth: "+8 new providers",
       icon: "👨‍🔧",
       color: "bg-purple-100 text-purple-600",
     },
     {
       title: "Total Bookings",
       value: "532",
       growth: "+18.2%",
       icon: "📋",
       color: "bg-orange-100 text-orange-600",
     },
     {
       title: "Total Revenue",
       value: "₹2.45L",
       growth: "+10.4%",
       icon: "₹",
       color: "bg-green-100 text-green-600",
     },
   ];
 
   const menuItems = [
     "Dashboard",
     "Providers",
     "Services",
     "Customers",
     "Bookings",
     "Request Transfers",
     "Payments",
     "Reviews",
     "Settings",
   ];
 
   const bookings = [
     {
       id: "#BK1025",
       customer: "Rahul Shah",
       service: "Plumbing",
       date: "19 Dec 2026",
       status: "Pending",
     },
     {
       id: "#BK1024",
       customer: "Priya Patel",
       service: "Electrician",
       date: "19 Dec 2026",
       status: "Accepted",
     },
     {
       id: "#BK1023",
       customer: "Amit Joshi",
       service: "Housekeeping",
       date: "18 Dec 2026",
       status: "Completed",
     },
     {
       id: "#BK1022",
       customer: "Neha Mehta",
       service: "Plumbing",
       date: "18 Dec 2026",
       status: "Rejected",
     },
   ];
 
   const statusColor = {
     Pending: "bg-yellow-100 text-yellow-700",
     Accepted: "bg-green-100 text-green-700",
     Completed: "bg-blue-100 text-blue-700",
     Rejected: "bg-red-100 text-red-700",
   };
 
   return (
     <div className="min-h-screen bg-slate-50 flex">
 
       {/* Sidebar */}
       <AdminAside/>
 
       {/* Main Content */}
       <main className="flex-1 min-w-0">
 
         {/* Header */}
         <header className="bg-white border-b px-5 md:px-8 py-5 flex justify-between items-center">
           <div>
             <p className="text-xs text-slate-400">
               ServicePro / {activePage}
             </p>
             <h1 className="text-2xl font-bold mt-1">
               {activePage}
             </h1>
           </div>
 
           <div className="flex items-center gap-4">
             <button className="text-xl">🔔</button>
 
             <div className="hidden sm:block text-right">
               <h4 className="font-semibold text-sm">Admin User</h4>
               <p className="text-xs text-slate-400">Super Admin</p>
             </div>
 
             <div className="w-10 h-10 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center font-bold">
               A
             </div>
           </div>
         </header>
 
         <div className="p-5 md:p-8">
 
          <Routes>
             <Route path='/dashbord' element={<AdminHome/>}></Route>
             <Route path='/provider' element={<AdminProviderIndex/>}></Route>
              
          </Routes>
 
         </div>
       </main>
     </div>
   )
}

export default AdminDashbord