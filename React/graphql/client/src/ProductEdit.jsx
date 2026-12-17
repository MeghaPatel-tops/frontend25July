import { useMutation, useQuery } from '@apollo/client/react';
import React from 'react'
import { useState } from 'react';
import { ADD_PRODUCT, GET_PRODUCTS, UPDATE_PRODUCT } from './gqltask';
import { useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';

function ProductEdit() {
       const id = useParams().id
       console.log(id);
       
      const [product,setProduct]=useState({})
       const {loading,error,data} = useQuery(GET_PRODUCTS)
        const [upPro] =useMutation(UPDATE_PRODUCT);
        const navigate = useNavigate()
        const handleChange = (e)=>{
            const {name,value}=e.target;
            setProduct({
                ...product,
                [name]:value
            })
        }
        
        useEffect(()=>{
            console.log("id",id);
            
             let editpro= data && data.products.find((index)=>index.id==id);
             console.log("editdata",editpro);
             
            setProduct(editpro)
        },[])
        const handleClick =async (e)=>{
            e.preventDefault();
            try {
                console.log(product);
             await upPro({
                variables:{
                    productname:product.productname,
                    price:parseFloat(product.price),
                    qty:parseInt(product.qty),
                    id:id
                }
             })
             navigate('/')

            } catch (error) {
                console.log(error);
                
            }
        }
        const container = {
        // minHeight: "100vh",
        padding:"100px",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        backgroundColor: "#f1f5f9"
      };
    
      const formStyle = {
        display: "flex",
        alignItems: "center",
        gap: "12px",
        backgroundColor: "white",
        padding: "25px",
        borderRadius: "10px",
        boxShadow: "0 5px 15px rgba(0,0,0,0.1)"
      };
    
      const inputStyle = {
        padding: "12px",
        border: "1px solid #cbd5e1",
        borderRadius: "6px",
        width: "160px",
        fontSize: "14px"
      };
    
      const buttonStyle = {
        padding: "12px 20px",
        backgroundColor: "#2563eb",
        color: "white",
        border: "none",
        borderRadius: "6px",
        cursor: "pointer"
      };
  return (
     <div style={container}>
        <h1>Edit</h1>
      <form style={formStyle} onSubmit={handleClick}>
        <input
          type="text"
          placeholder="Product Name"
          style={inputStyle}
          name='productname'
          onChange={handleChange}
          value={product && product.productname}
        />

        <input
          type="number"
          placeholder="Quantity"
          style={inputStyle}
          name='price'
          value={product && product.price}
            onChange={handleChange}
        />

        <input
          type="number"
          placeholder="Price"
          style={inputStyle}
          name='qty'
          value={product && product.qty}
            onChange={handleChange}
        />

        <button type="submit" style={buttonStyle}>
          Update Product
        </button>
      </form>

      {error && <p>{error.message}</p>}

      
    </div>
  )
}

export default ProductEdit