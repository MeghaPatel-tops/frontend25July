import { useEffect, useState } from 'react'


import { useDispatch, useSelector } from 'react-redux'
import { getProducts } from './Slice/ProductSlice'
import Todo from './Todo'

function App() {

  return (
    
    <>
      <Todo/>
    </>
  )
}

export default App
