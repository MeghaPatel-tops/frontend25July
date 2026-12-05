import { useEffect, useReducer, useState } from 'react'
import heroImg from './assets/hero.png'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import { NavLink, Route, Routes } from 'react-router-dom'
import Dashbord from './Components/Dashbord'
import About from './Components/About'
import Services from './Components/Services'
import Fruits from './Components/Fruits'
import Products from './Components/products'
import Login from './Components/Login'
import UserReducer from './feature/UserReducer'
import CounterParent from './Components/CounterParent'
import WordCountApp from './Components/WordCountApp'


function App() {
  const [count, setCount] = useState(0);
  const [state,dispatch]= useReducer(UserReducer,null)
  const loginUser = ()=>{
      let username= prompt("Enter username")
       dispatch({type:'login',uname:username})
       
  }
  const logoutUser = ()=>{
      alert(state)
       dispatch({type:'logout'})
  }

  useEffect(()=>{

  },[state])

  return (
    <>
      
       <ul className='flex gap-5 bg-gray-900 text-white px-12 py-5'>
          <li>
             <NavLink to={'/'}>Dashbord</NavLink>
          </li>
          <li>
             <NavLink to={'/about'}>About</NavLink>
          </li>
          <li>
             <NavLink to={'/services'}>Services</NavLink>
          </li>
          <li>
             <NavLink to={'/fruits'}>Fruits</NavLink>
          </li>
          <li>
             <NavLink to={'/product'}>Products</NavLink>
          </li>
           <li>
             {
                  state == null ?
                   <button onClick={loginUser}>
                     Login
                  </button>
                  :
                  <div>
                     <span>Welcome:{state}</span>
                      <button onClick={logoutUser}>
                     Logout
                  </button>
                  </div>
           
         
         }
           </li>
          
       </ul>

       <Routes>
           <Route path='/' element={<Dashbord/>}></Route>
           <Route path='/about' element={<About/>}></Route>
           <Route path='/fruits' element={<Fruits/>}></Route>
           <Route path='/product' element={<Products/>}></Route>
           <Route path='/login' element={<Login/>}></Route>
           <Route path='/counter' element={<CounterParent/>}></Route>
           <Route path='/countstr' element={<WordCountApp/>}></Route>
       </Routes>
    </>
  )
}

export default App
