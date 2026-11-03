const UserReducer = (state,action)=>{
   
    
    switch(action.type){
        case 'login':{
             state = action.uname
             return state
        }
        case 'logout':{
             state = null
             return state  
        }   
        default:
        return state;    
    }
}

export default UserReducer