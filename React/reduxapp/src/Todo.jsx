
import React, { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import { clearState, createTodo, deleteTodo, getTodos, updateTodo } from "./Slice/TodoSlice";

const Todo = () => {
  const [task,setTask]=useState({})
  const [edit,setEdit]=useState(null)
  const {loader,msg,error,todoArray}=useSelector(state=>state.todos)
  const dispatch = useDispatch()
  const handleChange = (e)=>{
      setTask({
           [e.target.name] : e.target.value
      })
  }

  const handleClick = ()=>{
      dispatch(createTodo(task))
      setTask({
         tname:""
      })
  } 
  const handleUpdate = () =>{
      console.log(task)
      console.log(edit);
      dispatch(updateTodo({id:edit,taskData:task}))
      setEdit(null)
      setTask({
         tname:""
      })
  }

  const editTodo=(id)=>{

      const singleTask = todoArray.find((index)=>index.id==id)
      console.log(singleTask)
      setTask(singleTask)
      setEdit(id)
  }

  useEffect(()=>{
      dispatch(getTodos())

  },[msg])
  
  useEffect(()=>{
    return ()=>{
        setTimeout(()=>{
          dispatch(clearState())
        },2000)
    }
  },[msg])

 
  return (
    <div className="container mt-5">
      <div className="row justify-content-center">
        <div className="col-md-7">

          <h2 className="text-center mb-4">Todo Application</h2>
          {
            loader && "loading......"
          }
          {
              msg && <p className="alert alert-success">{msg}</p>
          }
          {
              error && <p className="alert alert-danger">{error}</p>
          }
          {/* Add Todo Form */}
          <div className="card p-3 shadow-sm mb-4">
            <div className="input-group">
              <input
                type="text"
                className="form-control"
                placeholder="Enter todo task"
                name="tname"
                value={task.tname}
                onChange={handleChange}
              />
            {
              edit !=null ?
                <button className="btn btn-primary" onClick={handleUpdate}>
                Update Todo
              </button>:
                <button className="btn btn-primary" onClick={handleClick}>
                Add Todo
              </button>
            }
            </div>
          </div>

          {/* Todo Table */}
          <div className="card shadow-sm">
            <div className="card-body">
              <h5 className="mb-3">Todo List</h5>

              <table className="table table-bordered table-hover text-center">
                <thead className="table-dark">
                  <tr>
                    <th>#</th>
                    <th>Task</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {
                      todoArray && todoArray.map((index,i)=>(
                            <tr key={i}>
                    <td>{i+1}</td>
                    <td>{index.tname}</td>
                    <td>
                      <button className="btn btn-success btn-sm me-2" onClick={()=>{
                          editTodo(index.id)
                      }}>
                        Edit
                      </button>
                      <button className="btn btn-danger btn-sm" onClick={()=>{
                           
                           dispatch( deleteTodo(index.id))
                      }}>
                        Delete
                      </button>
                    </td>
                  </tr>
                      ))
                  }

                
                </tbody>
              </table>

            </div>
          </div>

        </div>
      </div>
    </div>
  );
};

export default Todo;
