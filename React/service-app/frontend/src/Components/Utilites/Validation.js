import { toast } from "react-toastify"

export const RegValiation = (UserObj)=>{
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    console.log(UserObj)
     if(UserObj.username=="" || UserObj.username.length<=3){
        toast.error("Enter Valid Username")
        return false
     }
     if(UserObj.password=="" || UserObj.password.length<=8){
        toast.error("Enter Valid Password")
        return false
     }
     if(!emailRegex.test(UserObj.email)){
        toast.error("Enter Valid Email")
        return false
     }

     //contact regex
     const contactRegex = /^[6-9]\d{9}$/;
     if(!contactRegex.test(UserObj.contact)){
        toast.error("Enter Valid Contact Number")
         return false
     }

     if(UserObj.home_address=="" ){
        toast.error("Enter  Address")
        return false
     }
     if(UserObj.area=="" ){
        toast.error("Enter  Area")
        return false
     }
     if(UserObj.pincode=="" ){
        toast.error("Enter  Pincode")
        return false
     }
     return true
}