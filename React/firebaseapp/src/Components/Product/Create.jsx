import React, { useState } from 'react'
import { db } from '../../Firesbase/db';
import { addDoc, collection } from 'firebase/firestore';
import { useNavigate } from 'react-router-dom';

function Create() {
    const [product,setProduct]=useState({})
    const navigate = useNavigate();

    const handleChange= (e)=>{
        const {name,value,type}= e.target;
        
        
        if(type=="file"){
            const file1 = e.target.files[0];
            if (file1) {
            const reader = new FileReader();

            reader.readAsDataURL(file1);

            reader.onload = () => {
                console.log(reader.result);
                 setProduct({
                    ...product, 
                    'pimage':reader.result,
                })
            };

            reader.onerror = (error) => {
                console.log("Error:", error);
            };
        }
        }else{
             setProduct({
            ...product, 
            [name]:value,
        })
        }
    }

    const handleClick = async(e)=>{
        e.preventDefault();
        try {
            const result = await addDoc(collection(db,"products"),product);
            alert("product created")
            navigate('/product')
        } catch (error) {
            console.log(error)
           alert("Error:",error.message)
        }
    }
  return (
    <div class="row justify-content-center">
        <div class="col-md-8 col-lg-6">

            <div class="card shadow border-0">
                <div class="card-header bg-primary text-white py-3">
                    <h4 class="mb-0">Add New Product</h4>
                </div>

                <div class="card-body p-4">

                    <form>

                      
                        <div class="mb-3">
                            <label class="form-label">Product Name</label>
                            <input type="text" class="form-control"
                            name='pname'
                            onChange={handleChange}
                                placeholder="Enter product name" 
                                required />
                        </div>

                        
                        <div class="mb-3">
                            <label class="form-label">Product Price (₹)</label>
                            <input type="number" class="form-control"
                            name='price'
                            onChange={handleChange}
                                placeholder="Enter product price"
                                min="0" step="0.01" required />
                        </div>

                       
                        <div class="mb-3">
                            <label class="form-label">Product Image</label>
                            <input type="file" 
                            name='pimage'
                            class="form-control"
                            onChange={handleChange}
                                accept="image/*" required />
                        </div>

                       
                        <div class="mb-3">
                            <label class="form-label">Description</label>
                            <textarea class="form-control" rows="4"
                                placeholder="Enter product description"
                                name='description'
                                onChange={handleChange}
                                required></textarea>
                        </div>

                        
                        <div class="d-flex gap-2">
                            <button type="submit" class="btn btn-primary" onClick={handleClick}>
                                Add Product
                            </button>

                          
                        </div>

                    </form>

                </div>
            </div>

        </div>
    </div>
  )
}

export default Create