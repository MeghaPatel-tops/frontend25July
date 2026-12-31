import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import axios from "axios";

export const createProduct = createAsyncThunk('createProduct',async(data)=>{
    try {
        let res = await axios.post('http://127.0.0.1:8000/api/products/',data);
        return {message:"Product Created"};
    } catch (error) {
        return error.message
    }
})

const ProductSlice = createSlice({
    name:'product',
    initialState:{
        error:null,
        msg:null,
        loader:false,
        productArray:[{pid:101,pname:"abc"}]
    },
    reducers:{},
    extraReducers:(builder)=>{
        builder.addCase(createProduct.pending,(state,action)=>{
            state.loader=true;
        })
        .addCase(createProduct.fulfilled,(state,action)=>{
             state.loader=false;
            state.msg=action.payload
        })
        .addCase(createProduct.rejected,(state,action)=>{
            state.loader=false;
            state.error=action.payload
        })
    }
})

const ProductReducer = ProductSlice.reducer;
export default ProductReducer