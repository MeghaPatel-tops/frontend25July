import axios from 'axios';
import React, { useEffect, useState } from 'react'

function AdminProviderIndex() {
  const [providerArray,setProviderArray]=useState([]);
  const token = JSON.parse(localStorage.getItem('service-token')).access

  const getProvider= async()=>{
     try {
        let res = await axios.get('http://127.0.0.1:8000/api/admin/providers',{
             headers:{
               Authorization:`Bearer ${token}`
             }
        })
        console.log(res);
        
     } catch (error) {
        console.log(error);
        
     }
  }

  useEffect(()=>{
    getProvider()
  },[])

  return (
    <div>AdminProviderIndex</div>
  )
}

export default AdminProviderIndex