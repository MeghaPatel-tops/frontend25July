import { useState } from 'react'
import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";
import './App.css'
import { Route, Routes } from 'react-router-dom'
import Dashbord from './Components/Dashbord'
import Login from './Components/Auth/Login'
import Registration from './Components/Auth/Registration'
import AdminDashbord from './Components/Admin/AdminDashbord';
import CustomerDashboard from './Components/Client/CustomerDashboard';
import ProviderDashboard from './Components/Provider/ProvideDashbord';

function App() {
  const [count, setCount] = useState(0)

  return (
    <>
      <ToastContainer
        position="top-right"
        autoClose={3000}
        theme="colored"
      />
        <Routes>
          <Route path='/' element={<Login/>}></Route>
          <Route path='/register' element={<Registration/>}></Route>
          <Route path='/home' element={<Dashbord/>}></Route>
          <Route path='/admin/*' element={<AdminDashbord/>}></Route>
          {/* <Route path='/admin/*'></Route> */}
          <Route path='/customer' element={<CustomerDashboard/>}></Route>
          <Route path='/provider' element={<ProviderDashboard/>}></Route>
        </Routes>
    </>
  )
}

export default App
