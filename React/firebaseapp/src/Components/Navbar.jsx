import React, { useContext, useEffect } from 'react'
import { NavLink } from 'react-router-dom'
import { UserContext } from '../context/UserContext'

function Navbar() {
    const {logged,setLogged}=useContext(UserContext)
    const logout = ()=>{
        localStorage.removeItem('loggedUser');
        setLogged(false)
    }
    useEffect(()=>{

    },[logged])
    return (
        <div>
            <nav className="navbar navbar-expand-sm bg-dark px-5 ">

                <div className="container-fluid">

                    <ul className="navbar-nav">
                        <li className="nav-item">
                            <NavLink className="nav-link text-white" to={'/product'}>Product</NavLink>
                        </li>
                        <li className="nav-item">
                            <a className="nav-link text-white" href="#">Link 2</a>
                        </li>
                        <li className="nav-item">
                            <a className="nav-link text-white" href="#">Link 3</a>
                        </li>
                        {
                            logged == true ?   <li className='nav-item ms-auto'>
                            <button className="nav-link text-white" onClick={logout}>Logout</button> </li>
                            :
                             <li className='nav-item ms-auto'>
                            <NavLink className="nav-link text-white" to={'/login'}>Login</NavLink> 
                        </li>
                        
                        }
                       
                    </ul>
                </div>

            </nav>
        </div>
    )
}

export default Navbar