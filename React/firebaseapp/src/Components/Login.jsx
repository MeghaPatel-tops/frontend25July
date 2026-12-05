import { signInWithPopup ,GoogleAuthProvider} from 'firebase/auth';

import React, { useContext } from 'react'
import { auth } from '../Firesbase/db';
import { useNavigate } from 'react-router-dom';
import { UserContext } from '../context/UserContext';


function Login() {
  const {logged,setLogged} = useContext(UserContext)
    const navigate = useNavigate();
    const loginWithGoogle = async()=>{
       try {
            const provider = new GoogleAuthProvider();
            const result = await signInWithPopup(
                auth,
                provider
            )
            const userData = result.user;
           
            const loggedUser = {
               accessToken:userData.accessToken,
               displayName:userData.displayName,
               email:userData.email,
               uid:userData.uid
            }
            setLogged(true)
            localStorage.setItem('loggedUser',JSON.stringify(loggedUser))
            navigate('/')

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