import ProductReducer from "../Slice/ProductSlice";

import { configureStore } from "@reduxjs/toolkit";

const store = configureStore({
   reducer:{
     "product":ProductReducer
   }
})

export default store