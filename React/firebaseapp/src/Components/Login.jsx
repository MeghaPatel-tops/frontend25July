import { signInWithPopup ,GoogleAuthProvider} from 'firebase/auth';

import React from 'react'
import { auth } from '../Firesbase/db';


function Login() {

    const loginWithGoogle = async()=>{
       try {
            const provider = new GoogleAuthProvider();
            const result = await signInWithPopup(
                auth,
                provider
            )
            const userData = result.user;
            console.log(userData)

       } catch (error) {
            console.log(error.message)
       }
    }
  return (
    <div className='contianer p-5'>
        <button className='btn btn-primary'
        onClick={loginWithGoogle}
        >Login With Google</button>
    </div>
  )
}

export default Login