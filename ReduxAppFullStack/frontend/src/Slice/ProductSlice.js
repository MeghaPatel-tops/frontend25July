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

export const getProductData = createAsyncThunk('getProductData',async()=>{
    try {
        let res = await axios.get('http://127.0.0.1:8000/api/products/')
        console.log(res.data);
        return res.data
        
    } catch (error) {
          return error.message
    }
}) 
export const deleteProduct = createAsyncThunk('deleteProduct',async(id)=>{
    try {
        let res = await axios.delete(`http://127.0.0.1:8000/api/products/${id}/`);
        return {msg:"Product Deleted"};
    } catch (error) {
        return error.message
    }
})
export const updateProduct = createAsyncThunk('updateProduct',async(data)=>{
    try {
        let res = await axios.put(`http://127.0.0.1:8000/api/products/${data.id}/`,data.product);
         return {msg:"Product Deleted"};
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
        productArray:[]
    },
    reducers:{},
    extraReducers:(builder)=>{
        builder.addCase(createProduct.pending,(state,action)=>{
            state.loader=true;
        })
        .addCase(createProduct.fulfilled,(state,action)=>{
             state.loader=false;
            state.msg=action.payload.message
        })
        .addCase(createProduct.rejected,(state,action)=>{
            state.loader=false;
            state.error=action.payload
        })
        .addCase(getProductData.pending,(state,action)=>{
            state.loader=true;
        })
        .addCase(getProductData.fulfilled,(state,action)=>{
            state.loader=false;
            state.productArray=action.payload
        })
        .addCase(getProductData.rejected,(state,action)=>{
            state.loader=false;
            state.error=action.payload
        })
         .addCase(deleteProduct.pending,(state,action)=>{
            state.loader=true;
        })
        .addCase(deleteProduct.fulfilled,(state,action)=>{
            state.loader=false;
            state.msg=action.payload.msg
        })
        .addCase(deleteProduct.rejected,(state,action)=>{
            state.loader=false;
            state.error=action.payload
        })
          .addCase(updateProduct.pending,(state,action)=>{
            state.loader=true;
        })
        .addCase(updateProduct.fulfilled,(state,action)=>{
            state.loader=false;
            state.msg=action.payload.msg
        })
        .addCase(updateProduct.rejected,(state,action)=>{
            state.loader=false;
            state.error=action.payload
        })
    }
})

const ProductReducer = ProductSlice.reducer;
export default ProductReducer