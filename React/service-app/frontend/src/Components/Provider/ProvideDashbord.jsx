
import React, { useState } from "react";

function ProviderDashboard() {
  const [activeTab, setActiveTab] = useState("Dashboard");

  const menu = [
    "Dashboard",
    "Business Profile",
    "My Services",
    "Requests",
    "Workers",
    "Job Allocation",
    "Earnings",
    "History"
  ];

  const stats = [
    { title: "Total Requests", value: 120, color: "blue" },
    { title: "Pending Requests", value: 15, color: "yellow" },
    { title: "Active Jobs", value: 8, color: "purple" },
    { title: "Total Workers", value: 12, color: "green" }
  ];

  const requests = [
    { id: 101, customer: "Rahul Sharma", service: "Plumbing", date: "24 Dec 2026", amount: 800, status: "Pending" },
    { id: 102, customer: "Priya Patel", service: "Electrician", date: "25 Dec 2026", amount: 1200, status: "Accepted" },
    { id: 103, customer: "Amit Shah", service: "House Keeping", date: "26 Dec 2026", amount: 1500, status: "Completed" }
  ];

  const workers = [
    { name: "Amit Patel", skill: "Electrician", status: "Available" },
    { name: "Rajesh Shah", skill: "Plumber", status: "Busy" },
    { name: "Karan Mehta", skill: "Plumber", status: "Available" }
  ];

  return (
    <div className="min-h-screen bg-gray-100 flex">

      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 text-white p-5">
        <h2 className="text-2xl font-bold mb-8">
          ServicePro
        </h2>

        <p className="text-gray-400 text-xs mb-4">
          PROVIDER PANEL
        </p>

        {menu.map((item) => (
          <button
            key={item}
            onClick={() => setActiveTab(item)}
            className={`w-full text-left px-4 py-3 rounded-lg mb-2 ${
              activeTab === item
                ? "bg-blue-600 text-white"
                : "text-gray-300 hover:bg-slate-800"
            }`}
          >
            {item}
          </button>
        ))}
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-8">

        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-800">
              {activeTab}
            </h1>
            <p className="text-gray-500 mt-1">
              Welcome back, Provider!
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button className="bg-white p-3 rounded-lg shadow">
              🔔
            </button>
            <div className="bg-blue-600 text-white w-11 h-11 rounded-full flex items-center justify-center font-bold">
              P
            </div>
          </div>
        </div>

        {activeTab === "Dashboard" && (
          <>
            {/* Statistics */}
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5 mb-8">
              {stats.map((item) => (
                <div key={item.title} className="bg-white p-6 rounded-xl shadow-sm">
                  <p className="text-gray-500">{item.title}</p>
                  <h2 className="text-3xl font-bold mt-3 text-gray-800">
                    {item.value}
                  </h2>
                </div>
              ))}
            </div>

            {/* Earnings */}
            <div className="bg-blue-600 text-white p-7 rounded-xl mb-8">
              <p className="text-blue-100">Monthly Earnings</p>
              <h2 className="text-4xl font-bold mt-2">₹45,800</h2>
              <p className="text-sm mt-2 text-blue-100">
                Your earnings this month
              </p>
            </div>

            {/* Requests Table */}
            <div className="bg-white rounded-xl shadow-sm p-6 mb-8">
              <h2 className="text-xl font-bold mb-5">
                Recent Service Requests
              </h2>

              <div className="overflow-x-auto">
                <table className="w-full text-left">
                  <thead className="bg-gray-100">
                    <tr>
                      <th className="p-3">Customer</th>
                      <th className="p-3">Service</th>
                      <th className="p-3">Date</th>
                      <th className="p-3">Amount</th>
                      <th className="p-3">Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {requests.map((request) => (
                      <tr key={request.id} className="border-b">
                        <td className="p-3">{request.customer}</td>
                        <td className="p-3">{request.service}</td>
                        <td className="p-3">{request.date}</td>
                        <td className="p-3">₹{request.amount}</td>
                        <td className="p-3">
                          <span className="bg-blue-100 text-blue-700 px-3 py-1 rounded-full text-sm">
                            {request.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Workers */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-xl font-bold mb-5">
                Available Workers
              </h2>

              <div className="grid md:grid-cols-3 gap-5">
                {workers.map((worker) => (
                  <div key={worker.name} className="border rounded-lg p-5">
                    <h3 className="font-bold text-lg">
                      {worker.name}
                    </h3>
                    <p className="text-gray-500 mt-1">
                      {worker.skill}
                    </p>
                    <span className={`inline-block mt-3 px-3 py-1 rounded-full text-sm ${
                      worker.status === "Available"
                        ? "bg-green-100 text-green-700"
                        : "bg-yellow-100 text-yellow-700"
                    }`}>
                      {worker.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </>
        )}

        {activeTab !== "Dashboard" && (
          <div className="bg-white p-10 rounded-xl shadow-sm">
            <h2 className="text-xl font-bold">{activeTab}</h2>
            <p className="text-gray-500 mt-2">
              Manage your {activeTab.toLowerCase()} here.
            </p>
          </div>
        )}

      </main>
    </div>
  );
}

export default ProviderDashboard;
