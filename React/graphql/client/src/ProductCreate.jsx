import { useMutation } from '@apollo/client/react';
import React from 'react'
import { useState } from 'react';
import { ADD_PRODUCT, GET_PRODUCTS } from './gqltask';
import { useNavigate } from 'react-router-dom';

function ProductCreate() {
    const [product,setProduct]=useState({})
    const [addPro,{ loading, error, data }] = useMutation(ADD_PRODUCT,{
      refetchQueries:{
        query:GET_PRODUCTS
      }
    });
    const navigate = useNavigate();
    const handleChange = (e)=>{
        const {name,value}=e.target;
        setProduct({
            ...product,
            [name]:value
        })
    }
    const handleClick =async (e)=>{
        e.preventDefault();
        try {
            console.log(product);
            await addPro({
                variables:{
                    productname:product.productname,
                    price:parseFloat(product.price),
                    qty:parseInt(product.qty)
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
      <form style={formStyle} onSubmit={handleClick}>
        <input
          type="text"
          placeholder="Product Name"
          style={inputStyle}
          name='productname'
          onChange={handleChange}
        />

        <input
          type="number"
          placeholder="Quantity"
          style={inputStyle}
          name='price'
            onChange={handleChange}
        />

        <input
          type="number"
          placeholder="Price"
          style={inputStyle}
          name='qty'
            onChange={handleChange}
        />

        <button type="submit" style={buttonStyle}>
          Add Product
        </button>
      </form>

      {error && <p>{error.message}</p>}

      {data && (
        <p>Product added: {data.addProduct.productname}</p>
      )}
    </div>
  )
}

export default ProductCreate