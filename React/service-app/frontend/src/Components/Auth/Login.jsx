
import axios from "axios";
import React, { useState } from "react";
import { NavLink, useNavigate } from "react-router-dom";
import { toast } from "react-toastify";

function Login() {
  const [formData, setFormData] = useState({
    email: "",
    password: "",
    role: "user"
  });
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async(e) => {
    e.preventDefault();
    
          try {
             
             let res = await axios.post('http://127.0.0.1:8000/api/auth/login/',formData);
             toast.success("User Loggedin")
             console.log(res.data);
             if(res.data){
                 const tokens = res.data.tokens || { access: res.data.access, refresh: res.data.refresh };
                 localStorage.setItem("service-token",JSON.stringify(tokens))
                 localStorage.setItem("service-user",JSON.stringify(res.data.user))
             }
            if(res.data.user.role=='admin'){
               navigate('/admin')
            }
            else  if(res.data.user.role=='provider'){
               navigate('/provider')
            }
            else  if(res.data.user.role=='customer'){
               navigate('/customer')
            }
            else{
               navigate('/Dashbord')
            }
             
            
   
          } catch (error) {
             toast.error(error.message)
          }
  };

  return (
    <div className="min-h-screen bg-slate-100 flex items-center justify-center p-4">

      <div className="w-full max-w-md bg-white rounded-2xl shadow-xl p-8">

        <h2 className="text-3xl font-bold text-center text-blue-900 mb-2">
          Welcome Back!
        </h2>

        <p className="text-center text-gray-500 mb-8">
          Login to your Service Provider Account
        </p>

        <form onSubmit={handleSubmit} className="space-y-5">

          {/* Email */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Email Address
            </label>

            <input
              type="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="Enter your email"
              required
              className="w-full border border-gray-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          {/* Password */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Password
            </label>

            <input
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Enter your password"
              required
              className="w-full border border-gray-300 rounded-lg px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>

          {/* Role Dropdown */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Login As
            </label>

            <select
              name="role"
              value={formData.role}
              onChange={handleChange}
              required
              className="w-full border border-gray-300 rounded-lg px-4 py-3 bg-white outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            >
              <option value="user">User</option>
              <option value="provider">Provider</option>
              <option value="admin">Admin</option>
            </select>
          </div>

          {/* Login Button */}
          <button
            type="submit"
            className="w-full bg-blue-700 hover:bg-blue-800 text-white font-semibold py-3 rounded-lg transition duration-300 shadow-md"
          >
            Login
          </button>

        </form>

        <p className="text-center text-sm text-gray-500 mt-6">
          Don't have an account?
          <NavLink to="/register" className="text-blue-700 font-semibold ml-1 hover:underline">
            Register
          </NavLink>
        </p>

      </div>
    </div>
  );
}

export default Login;
