import { useState } from 'react'
import heroImg from './assets/hero.png'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'

import { useQuery } from '@apollo/client/react'
import { GET_PRODUCTS } from './gqltask'
import ProductCreate from './ProductCreate'

function App() {
  const [count, setCount] = useState(0)
  const {loading,error,data} = useQuery(GET_PRODUCTS)
  console.log(data)

  if (loading) return (<p>loading......</p>)
  if (error)   return (<p>Error</p>)

  return (
    
    <>
      <ProductCreate/>
      <table>
           <tr>
            <th>Id</th>
            <th>Name</th>
            <th>Price</th>
            <th>Qty</th>
           </tr>

           {
              data && data.products.map((index)=>(
                  <tr>
                    <td>{index.id}</td>
                    <td>{index.productname}</td>
                    <td>{index.price}</td>
                    <td>{index.qty}</td>
                  </tr>
              ))
           }
      </table>
    </>
  )
}

export default App
