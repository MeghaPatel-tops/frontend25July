import React from 'react'
import { useMutation, useQuery } from '@apollo/client/react'
import { DEL_PRODUCT, GET_PRODUCTS } from './gqltask'
import ProductCreate from './ProductCreate'
import ProductEdit from './ProductEdit'
import { useEffect } from 'react'
import { useState } from 'react'
import { NavLink } from 'react-router-dom'

function ProductIndex() {
     const [count, setCount] = useState(0)
      const {loading,error,data} = useQuery(GET_PRODUCTS,{
        fetchPolicy:"network-only",
        notifyOnNetworkStatusChange:true
      })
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
   
     
      <NavLink to='/create' >Add New</NavLink>
      <table>
          <thead>
             <tr>
            <th>Id</th>
            <th>Name</th>
            <th>Price</th>
            <th>Qty</th>
            <th colSpan={2}>Action</th>
           </tr>
          </thead>

         <tbody>
              {
              data && data.products.map((index)=>(
                  <tr key={index.id}>
                    <td>{index.id}</td>
                    <td>{index.productname}</td>
                    <td>{index.price}</td>
                    <td>{index.qty}</td>
                    <td><button onClick={()=>{
                      delProdduct(index.id)
                    }}>Delete</button></td>
                     <td><NavLink to={`/edit/${index.id}`}>Edit</NavLink></td>
                  </tr>
              ))
           }
         </tbody>
      </table>
    </>
  )
}

export default ProductIndex