
import React, { useState } from "react";

function CustomerDashboard() {
  const [activeTab, setActiveTab] = useState("Dashboard");
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All");
  const [selectedService, setSelectedService] = useState(null);
  const [showBooking, setShowBooking] = useState(false);

  const services = [
    { id: 1, name: "Plumbing", category: "Plumbing", price: 500, provider: "ABC Plumbing Services", rating: 4.8, location: "Ahmedabad", description: "Pipe repair, leakage and bathroom fitting services." },
    { id: 2, name: "Electrical Repair", category: "Electrician", price: 700, provider: "Power Electrical Works", rating: 4.6, location: "Ahmedabad", description: "Electrical wiring, fan and switch repair." },
    { id: 3, name: "House Cleaning", category: "House Keeping", price: 1000, provider: "Clean Home Services", rating: 4.9, location: "Ahmedabad", description: "Complete home cleaning and housekeeping." },
    { id: 4, name: "Water Tap Repair", category: "Plumbing", price: 300, provider: "ABC Plumbing Services", rating: 4.5, location: "Ahmedabad", description: "Tap replacement and water leakage repair." }
  ];

  const [bookings, setBookings] = useState([
    { id: 101, service: "Plumbing", provider: "ABC Plumbing Services", date: "24 Dec 2026", amount: 500, status: "Confirmed", payment: "Paid" },
    { id: 102, service: "Electrical Repair", provider: "Power Electrical Works", date: "25 Dec 2026", amount: 700, status: "Pending", payment: "Unpaid" }
  ]);

  const filteredServices = services.filter((item) => {
    return (
      item.name.toLowerCase().includes(search.toLowerCase()) &&
      (category === "All" || item.category === category)
    );
  });

  const handleBooking = (e) => {
    e.preventDefault();

    const form = e.target;

    const newBooking = {
      id: Date.now(),
      service: selectedService.name,
      provider: selectedService.provider,
      date: form.date.value,
      amount: selectedService.price,
      status: "Pending",
      payment: "Unpaid"
    };

    setBookings([...bookings, newBooking]);
    setShowBooking(false);
    setSelectedService(null);
    setActiveTab("My Bookings");
    alert("Service request submitted successfully!");
  };

  const handlePayment = (id) => {
    setBookings(bookings.map((booking) =>
      booking.id === id
        ? { ...booking, payment: "Paid" }
        : booking
    ));
    alert("Demo payment successful!");
  };

  const menu = [
    "Dashboard",
    "Browse Services",
    "My Bookings",
    "Booking History",
    "My Profile",
    "Reviews"
  ];

  return (
    <div className="min-h-screen bg-gray-100 flex">

      {/* Sidebar */}
      <aside className="w-64 bg-slate-900 text-white p-5">
        <h2 className="text-2xl font-bold mb-8">ServicePro</h2>

        <p className="text-gray-400 text-xs mb-4">CUSTOMER PANEL</p>

        {menu.map((item) => (
          <button
            key={item}
            onClick={() => setActiveTab(item)}
            className={`w-full text-left px-4 py-3 rounded-lg mb-2 ${
              activeTab === item
                ? "bg-blue-600"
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
              Welcome back, Customer!
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button className="bg-white p-3 rounded-lg shadow">🔔</button>
            <div className="bg-blue-600 text-white w-11 h-11 rounded-full flex items-center justify-center font-bold">
              C
            </div>
          </div>
        </div>

        {/* Dashboard */}
        {activeTab === "Dashboard" && (
          <>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-8">
              {[
                { title: "Total Bookings", value: bookings.length },
                { title: "Active Bookings", value: bookings.filter(b => b.status !== "Completed").length },
                { title: "Completed Jobs", value: bookings.filter(b => b.status === "Completed").length }
              ].map((item) => (
                <div key={item.title} className="bg-white p-6 rounded-xl shadow-sm">
                  <p className="text-gray-500">{item.title}</p>
                  <h2 className="text-3xl font-bold mt-3">{item.value}</h2>
                </div>
              ))}
            </div>

            <div className="bg-blue-600 text-white rounded-xl p-8 mb-8">
              <h2 className="text-2xl font-bold">Need a Service?</h2>
              <p className="mt-2 text-blue-100">
                Find trusted professionals for your home services.
              </p>
              <button
                onClick={() => setActiveTab("Browse Services")}
                className="mt-5 bg-white text-blue-700 px-5 py-3 rounded-lg font-semibold"
              >
                Explore Services
              </button>
            </div>

            <h2 className="text-xl font-bold mb-4">Recent Bookings</h2>
            <BookingTable bookings={bookings.slice(0, 3)} />
          </>
        )}

        {/* Browse Services */}
        {activeTab === "Browse Services" && (
          <>
            <div className="flex flex-col md:flex-row gap-4 mb-6">
              <input
                type="text"
                placeholder="Search services..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="flex-1 p-3 border rounded-lg"
              />

              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="p-3 border rounded-lg"
              >
                <option value="All">All Categories</option>
                <option value="Plumbing">Plumbing</option>
                <option value="Electrician">Electrician</option>
                <option value="House Keeping">House Keeping</option>
              </select>
            </div>

            <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-6">
              {filteredServices.map((service) => (
                <div key={service.id} className="bg-white rounded-xl shadow-sm p-6">
                  <div className="bg-blue-100 w-14 h-14 rounded-xl flex items-center justify-center text-2xl mb-4">
                    🛠️
                  </div>

                  <h3 className="text-xl font-bold">{service.name}</h3>
                  <p className="text-gray-500 mt-2">{service.description}</p>

                  <p className="mt-3 text-sm">
                    Provider: {service.provider}
                  </p>
                  <p className="text-sm text-gray-500">
                    Location: {service.location}
                  </p>
                  <p className="text-yellow-500 mt-2">⭐ {service.rating}</p>

                  <div className="flex justify-between items-center mt-5">
                    <h3 className="text-xl font-bold text-blue-600">
                      ₹{service.price}
                    </h3>

                    <button
                      onClick={() => {
                        setSelectedService(service);
                        setShowBooking(true);
                      }}
                      className="bg-blue-600 text-white px-4 py-2 rounded-lg"
                    >
                      Book Now
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}

        {/* Booking Form */}
        {showBooking && selectedService && (
          <div className="bg-white p-6 rounded-xl shadow-sm max-w-2xl">
            <h2 className="text-xl font-bold mb-5">
              Book {selectedService.name}
            </h2>

            <form onSubmit={handleBooking} className="space-y-4">
              <div>
                <label className="block mb-2">Service Address</label>
                <textarea required name="address" className="w-full border p-3 rounded-lg" />
              </div>

              <div>
                <label className="block mb-2">Description</label>
                <textarea required name="description" className="w-full border p-3 rounded-lg" />
              </div>

              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <label className="block mb-2">Preferred Date</label>
                  <input required type="date" name="date" min={new Date().toISOString().split("T")[0]} className="w-full border p-3 rounded-lg" />
                </div>

                <div>
                  <label className="block mb-2">Preferred Time</label>
                  <input required type="time" name="time" className="w-full border p-3 rounded-lg" />
                </div>
              </div>

              <div>
                <label className="block mb-2">Upload Image (Optional)</label>
                <input type="file" accept="image/*" name="image" className="w-full border p-3 rounded-lg" />
              </div>

              <p className="font-bold text-lg">
                Estimated Price: ₹{selectedService.price}
              </p>

              <div className="flex gap-3">
                <button type="submit" className="bg-blue-600 text-white px-6 py-3 rounded-lg">
                  Submit Request
                </button>

                <button
                  type="button"
                  onClick={() => setShowBooking(false)}
                  className="bg-gray-200 px-6 py-3 rounded-lg"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {/* My Bookings */}
        {(activeTab === "My Bookings" || activeTab === "Booking History") && (
          <>
            <BookingTable
              bookings={
                activeTab === "Booking History"
                  ? bookings.filter(b => b.status === "Completed")
                  : bookings
              }
            />

            <div className="grid md:grid-cols-2 gap-5 mt-6">
              {bookings.filter(b => b.payment === "Unpaid").map((booking) => (
                <div key={booking.id} className="bg-white p-5 rounded-xl shadow-sm">
                  <h3 className="font-bold">{booking.service}</h3>
                  <p className="text-gray-500 mt-1">{booking.provider}</p>
                  <p className="mt-2">Amount: ₹{booking.amount}</p>

                  <button
                    onClick={() => handlePayment(booking.id)}
                    className="bg-green-600 text-white px-4 py-2 rounded-lg mt-4"
                  >
                    Pay Now
                  </button>
                </div>
              ))}
            </div>
          </>
        )}

        {/* Profile */}
        {activeTab === "My Profile" && (
          <div className="bg-white p-6 rounded-xl shadow-sm max-w-2xl">
            <h2 className="text-xl font-bold mb-5">Customer Profile</h2>

            <form className="grid md:grid-cols-2 gap-5">
              <input className="border p-3 rounded-lg" defaultValue="Megha Patel" placeholder="Full Name" />
              <input className="border p-3 rounded-lg" defaultValue="megha@gmail.com" placeholder="Email" />
              <input className="border p-3 rounded-lg" placeholder="Contact Number" />
              <input className="border p-3 rounded-lg" placeholder="Area" />
              <input className="border p-3 rounded-lg" placeholder="Pincode" />
              <input className="border p-3 rounded-lg" placeholder="Address" />
              <button type="button" className="bg-blue-600 text-white p-3 rounded-lg md:col-span-2">
                Update Profile
              </button>
            </form>
          </div>
        )}

        {/* Reviews */}
        {activeTab === "Reviews" && (
          <div className="bg-white p-6 rounded-xl shadow-sm max-w-2xl">
            <h2 className="text-xl font-bold mb-5">Submit Review</h2>

            <form className="space-y-4" onSubmit={(e) => {
              e.preventDefault();
              alert("Review submitted successfully!");
              e.target.reset();
            }}>
              <select required className="w-full border p-3 rounded-lg">
                <option value="">Select Booking</option>
                {bookings.filter(b => b.status === "Completed").map(b => (
                  <option key={b.id}>{b.service} - {b.provider}</option>
                ))}
              </select>

              <select required className="w-full border p-3 rounded-lg">
                <option value="">Select Rating</option>
                <option>⭐ 1</option>
                <option>⭐⭐ 2</option>
                <option>⭐⭐⭐ 3</option>
                <option>⭐⭐⭐⭐ 4</option>
                <option>⭐⭐⭐⭐⭐ 5</option>
              </select>

              <textarea required placeholder="Write your review..." className="w-full border p-3 rounded-lg" />

              <button className="bg-blue-600 text-white px-6 py-3 rounded-lg">
                Submit Review
              </button>
            </form>
          </div>
        )}

      </main>
    </div>
  );
}

function BookingTable({ bookings }) {
  return (
    <div className="bg-white rounded-xl shadow-sm overflow-x-auto">
      <table className="w-full text-left">
        <thead className="bg-gray-100">
          <tr>
            <th className="p-4">Service</th>
            <th className="p-4">Provider</th>
            <th className="p-4">Date</th>
            <th className="p-4">Amount</th>
            <th className="p-4">Booking Status</th>
            <th className="p-4">Payment Status</th>
          </tr>
        </thead>

        <tbody>
          {bookings.map((booking) => (
            <tr key={booking.id} className="border-t">
              <td className="p-4">{booking.service}</td>
              <td className="p-4">{booking.provider}</td>
              <td className="p-4">{booking.date}</td>
              <td className="p-4">₹{booking.amount}</td>
              <td className="p-4">{booking.status}</td>
              <td className="p-4">{booking.payment}</td>
            </tr>
          ))}

          {bookings.length === 0 && (
            <tr>
              <td colSpan="6" className="text-center p-6 text-gray-500">
                No bookings found.
              </td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}

export default CustomerDashboard;
