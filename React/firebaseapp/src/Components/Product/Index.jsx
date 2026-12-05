import { collection, deleteDoc, doc, getDocs } from 'firebase/firestore'
import React, { useContext, useEffect, useLayoutEffect, useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { db } from '../../Firesbase/db'
import { UserContext } from '../../context/UserContext'

function Index() {
    const {logged}=useContext(UserContext)
  const [productarray ,setProductarray]=useState([])
  const [flag,setFlag]=useState(0)
  const navigate = useNavigate();
  const getProductData = async()=>{
     try {
     const docRef = collection(db,'products')
        const querySnap = await getDocs(docRef);
        let products =[];
        querySnap.forEach((doc)=>{
             products.push({id:doc.id,...doc.data()})
        })

        setProductarray(products)
        
        
     } catch (error) {
        console.log(error);
        
     }
  }

  const deleteProduct = async(id)=>{
      try {
        const docRef = doc(db,"products",id);
        const result = await deleteDoc(docRef);
        setFlag(1)
        alert("Product Deleted")
      } catch (error) {
        console.log(error);
        
      }
  }

  useLayoutEffect(()=>{
        
        if(!logged){
            alert("login first")
            navigate('/login')
        }
  },[flag,navigate])

  if (!logged) {
    return null;
}
  useEffect(()=>{
    getProductData();
  },[flag])

  return (
    <div className='conatiner p-5'>
        <div className="row">
             <div className="col-md-2">
                <NavLink to={'/product/create'}  className="btn btn-primary">Create</NavLink>
             </div>
        </div>
        <div className="container mt-5">
            <div className="card shadow border-0">
                <div className="card-header bg-primary text-white py-3">
                    <h4 className="mb-0">Product Management</h4>
                </div>

                <div className="card-body">
                    <div className="table-responsive">
                        <table className="table table-bordered table-hover align-middle text-center">
                            <thead className="table-dark">
                                <tr>
                                    <th>ID</th>
                                    <th>Product Name</th>
                                    <th>Image</th>
                                    <th>Price</th>
                                    <th>Description</th>
                                    <th>Action</th>
                                </tr>
                            </thead>

                            <tbody>
                               

                            {
                               productarray && productarray.map((index,i)=>(
                                  <tr key={index.id}>
                                    <td>{i+1}</td>
                                    <td>{index.pname}</td>
                                    <td>
                                      <img src={index.pimage} alt="" height={'100px'} width={'100px'} />
                                    </td>
                                     <td>{index.price}</td>
                                     <td> <td>{index.description}</td></td>
                                    <td>
                                        <NavLink className="btn btn-sm btn-warning me-2" to={'/product/edit/'+index.id}>Edit</NavLink>
                                        <button className="btn btn-sm btn-danger" onClick={()=>{
                                          deleteProduct(index.id)
                                        }}>Delete</button>
                                    </td>
                                </tr>
                               ))
                            }

                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    </div>
  )
}

export default Index