import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import axios from "axios";

export const getProducts = createAsyncThunk('getProducts',async()=>{
     try {
        const result = await axios.get('https://fakestoreapi.com/products');
        const productData = result.data;
        return productData
     } catch (error) {
        return error.message
     }
})

const ProductSlice = createSlice({
    name:'product',
    initialState:{
        productArray:null,
        singleProduct:{},
        productMsg:null,
        productError:null,
        productLoader:null
    },
    reducers:{},
  extraReducers: (builder) => {

    builder
        .addCase(getProducts.pending, (state, action) => {
            console.log("here");
            state.productLoader = true;
            state.productError = null;
        })

        .addCase(getProducts.fulfilled, (state, action) => {
            state.productLoader = false;
            state.productArray = action.payload;
        })

        .addCase(getProducts.rejected, (state, action) => {
            state.productLoader = false;
            state.productError = action.payload;
        });

}
})

const productReducder = ProductSlice.reducer;
export default productReducder