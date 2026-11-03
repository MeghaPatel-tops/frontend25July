import React, { useState } from 'react'
import CounterChild from './CounterChild'

function CounterParent() {
    const [count,setCount]=useState(0)
  return (
    <div>CounterParent
        <br />
        <button  className=" border px-5 py-2 rounded" onClick={()=>{
            setCount(count+1)
        }}>Incre</button>
        <CounterChild/>
    </div>
  )
}

export default CounterParent