import React from 'react'
import { NavLink } from 'react-router-dom'

function Navbar() {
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
                        
                        <li className='nav-item ms-auto'>
                            <NavLink className="nav-link text-white" to={'/login'}>Login</NavLink> 
                        </li>
                    </ul>
                </div>

            </nav>
        </div>
    )
}

export default Navbar