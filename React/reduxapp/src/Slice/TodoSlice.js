import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import axios from "axios";

export const createTodo = createAsyncThunk('createTodo',async(data)=>{
    try {
        const result = await axios.post('http://localhost:3000/todos',data);
        return {msg:"Todo Created"}
    } catch (error) {
        return {err:error.message}
    }
})



export const getTodos = createAsyncThunk('getTodos',async()=>{
   try {
      const result = await axios.get('http://localhost:3000/todos')

      return {data:result.data}
   } catch (error) {
        return {err:error.message}
   }
})

export const deleteTodo = createAsyncThunk('deleteTodo',async(id)=>{
    try {
        const result = await axios.delete(`http://localhost:3000/todos/${id}`)
        return {msg:"Todo Deleted"}
    } catch (error) {
         return {err:error.message}
    }
})

export const updateTodo = createAsyncThunk('updateTodo',async(data)=>{
    try {
        const result = await axios.put(`http://localhost:3000/todos/${data.id}`,data.taskData);
        return {msg:"Todo Updated"}
    } catch (error) {
        return {err:error.message}
    }
})

const TodoSlice = createSlice({
    name:"todos",
    initialState:{
        todoArray:null,
        singleTodo:null,
        msg:null,
        error:null,
        loader:null
    },
    reducers:{
        clearState:(state)=>{
              state.msg=null,
              state.error=null,
              state.loader=null
        }
    },
    extraReducers:(builder)=>{
        builder.addCase(createTodo.pending,(state,action)=>{
            state.loader = true
        })
        .addCase(createTodo.fulfilled,(state,action)=>{
            state.loader=false
            state.msg=action.payload.msg
        })
        .addCase(createTodo.rejected,(state,action)=>{
            state.loader=false
            state.error=action.payload.err
        })
        .addCase(getTodos.pending,(state,action)=>{
            state.loader = true
        })
        .addCase(getTodos.fulfilled,(state,action)=>{
            state.loader=false
            state.todoArray=action.payload.data
        })
        .addCase(getTodos.rejected,(state,action)=>{
            state.loader=false
            state.error=action.payload.err
        })
         .addCase(deleteTodo.pending,(state,action)=>{
            state.loader = true
        })
        .addCase(deleteTodo.fulfilled,(state,action)=>{
            state.loader=false
            state.msg=action.payload.msg
        })
        .addCase(deleteTodo.rejected,(state,action)=>{
            state.loader=false
            state.error=action.payload.err
        })
         .addCase(updateTodo.pending,(state,action)=>{
            state.loader = true
        })
        .addCase(updateTodo.fulfilled,(state,action)=>{
            state.loader=false
            state.msg=action.payload.msg
        })
        .addCase(updateTodo.rejected,(state,action)=>{
            state.loader=false
            state.error=action.payload.err
        })
    }
})

const TodoReducer = TodoSlice.reducer;
export const {clearState} = TodoSlice.actions
export default TodoReducer
