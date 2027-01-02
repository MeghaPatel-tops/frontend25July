import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useDispatch, useSelector } from 'react-redux';
import { deleteProduct, getProductData } from './Slice/ProductSlice';
import { NavLink } from 'react-router-dom';

function ViewProduct() {
   const {productArray,loader,error,msg}=  useSelector((state)=>state.product)
  
   const dispatch = useDispatch();

   useEffect(()=>{
       dispatch(getProductData())
   },[dispatch,msg])

 
   
    return (

       <div className="container mx-auto px-4 mt-10">

    {/* Loader */}
    {loader && (
        <p className="text-blue-600 font-semibold mb-4">
            Loading.....
        </p>
    )}

    {/* Error */}
    {error && (
        <p className="text-red-500 font-medium mb-4">
            {error}
        </p>
    )}

    {msg && (
        <p className="text-green-500 font-medium mb-4">
            {msg}
        </p>
    )}

    <h2 className="text-2xl font-bold mb-6 text-gray-800">
        All Products
    </h2>

    <div className="overflow-x-auto shadow-md rounded-lg">

        <table className="w-full text-sm text-left text-gray-600">

            <thead className="text-xs text-white uppercase bg-blue-600">

                <tr>
                    <th className="px-6 py-4">ID</th>
                    <th className="px-6 py-4">Image</th>
                    <th className="px-6 py-4">Product Name</th>
                    <th className="px-6 py-4">Description</th>
                    <th className="px-6 py-4">Price</th>
                    <th className="px-6 py-4">Action</th>
                </tr>

            </thead>

            <tbody>

                {productArray && productArray.map((p) => (

                    <tr
                        key={p.id}
                        className="bg-white border-b hover:bg-gray-100"
                    >

                        <td className="px-6 py-4">
                            {p.id}
                        </td>

                        <td className="px-6 py-4">
                            <img
                                src={p.image}
                                alt={p.name}
                                className="w-16 h-16 object-cover rounded"
                            />
                        </td>

                        <td className="px-6 py-4 font-semibold text-gray-900">
                            {p.name}
                        </td>

                        <td className="px-6 py-4">
                            {p.description}
                        </td>

                        <td className="px-6 py-4 font-semibold text-green-600">
                            ₹ {p.price}
                        </td>
                        <td>
                            <button className='bg-red-900 text-white py-1 px-3' onClick={()=>{
                                dispatch(deleteProduct(p.id))
                            }}>DELETE</button>
                            <NavLink  className='bg-green-900 text-white py-1 px-3' to={'/edit/'+p.id}>Edit</NavLink>
                        </td>

                       

                    </tr>

                ))}

            </tbody>

        </table>

    </div>

</div>

    );

}

export default ViewProduct;