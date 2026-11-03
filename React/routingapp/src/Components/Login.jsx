import React, { useReducer, useState } from 'react'
import UserReducer from '../feature/UserReducer';
import { useNavigate } from 'react-router-dom';

function Login() {
    const [uname,setUname]= useState("");
    const [state,dispatch]=useReducer(UserReducer,"")
    const navigate = useNavigate();

    const handleChange = (e)=>{
        setUname(e.target.value)
    }

    const handleSubmit = (e)=>{
   
    }
  return (
    <div className='px-12 py-20 flex justify-center items-center'>
            <div className='border border-gray-300 rounded p-5'>
                <h2 className='text-3xl font-bolder text-center'>Login Form</h2>
                <form action="" method='post' onSubmit={handleSubmit}>
                    <div className='py-5 px-5 '>
                          <label htmlFor="">Enter Username</label>
                          <input type="text" name="Username" id="" className='mx-2 border ' onChange={handleChange} />
                    </div>
                    <div className='my-2 mx-auto flex justify-center'>
                        <button type='submit' className='border rounded'>Submit</button>
                    </div>
                  
                </form>
            </div>
    </div>
  )
}

export default Login