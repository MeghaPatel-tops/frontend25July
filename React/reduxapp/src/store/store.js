import { configureStore } from "@reduxjs/toolkit";
import productReducder from "../Slice/ProductSlice";
import TodoReducer from "../Slice/TodoSlice";


const store = configureStore({
    reducer:{
        'product':productReducder,
        'todos':TodoReducer
    }
})

export default store