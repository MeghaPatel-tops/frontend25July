import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useSelector } from 'react-redux';

function ViewProduct() {
   const {productArray}=  useSelector((state)=>state.product)
   console.log(productArray);
   
    return (

        <div className="container mt-5">

            <h2 className="mb-4">All Products</h2>

            <div className="row">

                {products.map((p) => (

                    <div className="col-md-4 mb-4" key={p.id}>

                        <div className="card shadow h-100">

                            <img
                                src={p.image}
                                className="card-img-top"
                                alt={p.pname}
                                style={{
                                    height: "220px",
                                    objectFit: "cover"
                                }}
                            />

                            <div className="card-body">

                                <h5 className="card-title">
                                    {p.pname}
                                </h5>

                                <p>{p.description}</p>

                                <h5 className="text-success">
                                    ₹ {p.price}
                                </h5>

                                <p>
                                    Quantity: {p.qty}
                                </p>

                            </div>

                        </div>

                    </div>

                ))}

            </div>

        </div>

    );

}

export default ViewProduct;