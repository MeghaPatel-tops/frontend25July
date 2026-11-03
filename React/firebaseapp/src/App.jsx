import { useState } from 'react'
import heroImg from './assets/hero.png'
import reactLogo from './assets/react.svg'
import viteLogo from './assets/vite.svg'
import './App.css'
import { db } from './Firebase/Firebase'
import { addDoc, collection } from 'firebase/firestore'

function App() {
 

  const handleClick = async()=>{
    console.log("btn clicked")
    try {
      const postObj= {title:"test Post",descripotion:"test description"}
        const docResult = await addDoc(collection(db,"posts"),postObj);
        console.log(postObj);
        
    } catch (error) {
        console.log(error);
        
    }
  }

  return (
    <>
       <button onClick={handleClick}>
        Click
       </button>
       
    </>
  )
}

export default App
