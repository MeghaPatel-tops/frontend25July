import React, { useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom';

function AdminAside() {
    const [activePage, setActivePage] = useState("Dashboard");
    const navigate = useNavigate();
    const menuItems = [
        "Dashboard",
        "Providers",
        //  "Services",
        //  "Customers",
        //  "Bookings",
        //  "Request Transfers",
        //  "Payments",
        //  "Reviews",
        //  "Settings",
    ];

    return (
        <div>  <aside className="w-64 bg-slate-950 text-white min-h-screen p-5 hidden md:flex flex-col">

            <h2 className="text-2xl font-bold mb-10">
                Service<span className="text-blue-500">Pro</span>
            </h2>

            <p className="text-xs text-slate-500 uppercase mb-4">
                Main Menu
            </p>

            <nav className="space-y-2 flex-1">
                <ul>
                    <li>
                        <NavLink to={'/admin/dashbord'} className={`w-full text-left px-4 py-3 rounded-lg transition `} >
                            Dashbord</NavLink>
                    </li>
                    <li>
                        <NavLink to={'/admin/provider'} className={`w-full text-left px-4 py-3 rounded-lg transition `} >
                            Provider</NavLink>
                    </li>
                </ul>

            </nav>


        </aside></div>
    )
}

export default AdminAside