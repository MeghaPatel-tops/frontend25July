import { useState } from 'react'
import heroImg from './assets/hero.png'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import { Routes,Route, NavLink } from 'react-router-dom'

import { useMutation, useQuery } from '@apollo/client/react'
import { DEL_PRODUCT, GET_PRODUCTS } from './gqltask'
import ProductCreate from './ProductCreate'
import ProductEdit from './ProductEdit'
import { useEffect } from 'react'
import ProductIndex from './ProductIndex'

function App() {
  const [count, setCount] = useState(0)
  const {loading,error,data} = useQuery(GET_PRODUCTS)
  const [edit,setEdit]=useState(null)
  const [editData,setEditdata]=useState({})
  const [delPro]= useMutation(DEL_PRODUCT,{
     refetchQueries:[
       {
        query:GET_PRODUCTS
       }
     ]
  })
 

  const delProdduct = (id)=>{
     
      delPro({
        variables:{
           id:id
        }
      })
  }

  

  if (loading) return (<p>loading......</p>)
  if (error)   return (<p>Error</p>)
  // useEffect(()=>{

  // },[])
  return (
    
    <>
    <Routes>
        <Route path="/" element={<ProductIndex/>}>
            
        </Route>
        <Route path="/create" element={<ProductCreate/>}>
            
        </Route>
        
        <Route path="/edit/:id" element={<ProductEdit/>}>
            
        </Route>
    </Routes>
     
     
    
    </>
  )
}

export default App
