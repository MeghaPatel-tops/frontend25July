import React, { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import { getProductData, updateProduct } from './Slice/ProductSlice';

function ProductEdit() {
    const {loader,msg,error,productArray}=useSelector((state)=>state.product)
     const [product, setProduct] = useState({
            name: "",
            price: "",
            description: "",
            qty: ""
        });
        const dispatch = useDispatch();
        const id = useParams().id
        const navigate = useNavigate();
    
        const [image, setImage] = useState(null);
    
        const handleChange = (e) => {
    
            setProduct({
                ...product,
                [e.target.name]: e.target.value
            });
    
        };
    
        const handleSubmit = async (e) => {
    
            e.preventDefault();
    
            const formData = new FormData();
    
            formData.append("name", product.name);
            formData.append("price", product.price);
            formData.append("description", product.description);
            formData.append("qty", product.qty);
            formData.append("image", image);
            dispatch(updateProduct({id:id,product:formData}))
           navigate('/view')
           
          
    
        };

        const getProductById=()=>{
            let findProduct = productArray.find((index)=>index.id==id)
            console.log(findProduct);
            setProduct(findProduct)
            
        }
        useEffect(()=>{
             if(productArray.length <= 0){
                dispatch(getProductData())
            }
        },[])

        useEffect(()=>{
           

            console.log("all procut get",productArray);
            getProductById()

        },[productArray,dispatch])
  return (
    <div className="max-w-xl mx-auto mt-10 px-4">

    <div className="bg-white shadow-lg rounded-xl p-6">

        <h3 className="text-2xl font-bold mb-6 text-gray-800">
            Add New Product
        </h3>
        {
            loader && <p>Loading....</p>
        }
        {
            msg && <p>{msg}</p>
        }
        {
            error && <p>{error}</p>
        }

        <form onSubmit={handleSubmit}>

            <div className="mb-4">
                <label className="block mb-2 font-medium text-gray-700">
                    Product Name
                </label>

                <input
                    type="text"
                    name="name"
                    className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={product.name ?? ""}
                    onChange={handleChange}
                    required
                />
            </div>

            <div className="mb-4">
                <label className="block mb-2 font-medium text-gray-700">
                    Price
                </label>

                <input
                    type="number"
                    name="price"
                    className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={product.price ??""}
                    onChange={handleChange}
                    required
                />
            </div>

            <div className="mb-4">
                <label className="block mb-2 font-medium text-gray-700">
                    Description
                </label>

                <textarea
                    name="description"
                    className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={product.description ??""}
                    onChange={handleChange}
                    rows="4"
                    required
                />
            </div>

            <div className="mb-4">
                <label className="block mb-2 font-medium text-gray-700">
                    Quantity
                </label>

                <input
                    type="number"
                    name="qty"
                    className="w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    value={product.qty ?? 1}
                    onChange={handleChange}
                    required
                />
            </div>

            <div className="mb-5">
                <label className="block mb-2 font-medium text-gray-700">
                    Product Image
                </label>

                <input
                    type="file"
                    className="w-full border border-gray-300 rounded-lg px-3 py-2 file:mr-4 file:rounded-md file:border-0 file:bg-blue-50 file:px-3 file:py-2 file:text-blue-700"
                    accept="image/*"
                    onChange={(e) => setImage(e.target.files[0])}
                    required
                />
            </div>

            <button
                type="submit"
                className="bg-blue-600 hover:bg-blue-700 text-white font-semibold px-6 py-3 rounded-lg transition duration-300"
            >
                Add Product
            </button>

        </form>

    </div>

</div>
  )
}

export default ProductEdit