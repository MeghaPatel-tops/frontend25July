import { useState } from 'react'
import heroImg from './assets/hero.png'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
// import './App.css'
import { addDoc, collection } from 'firebase/firestore'
import { db } from './Firesbase/db'
import { Route,Routes } from 'react-router-dom'
import Home from './Components/Home'
import Navbar from './Components/Navbar'
import Index from './Components/Product/Index'
import Create from './Components/Product/Create'
import Edit from './Components/Product/Edit'
import Login from './Components/Login'


function App() {
 

  return (
    <>
     
      <div className="container-fuild">
          <Navbar/>
           <div className="container">
               <Routes>
              <Route path='/' element={<Home/>}></Route>
              <Route path='/product' element={<Index/>}></Route>
              <Route path='/product/create' element={<Create/>}></Route>
              <Route path='/product/edit/:id' element={<Edit/>}></Route>
              <Route path='/login' element={<Login/>}></Route>
          </Routes>
           </div>
      </div>
    </>
  )
}

export default App
