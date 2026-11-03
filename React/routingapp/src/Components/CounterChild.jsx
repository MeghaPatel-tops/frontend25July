import React,{memo} from 'react'

const CounterChild = memo(function CounterChild() {
    console.log("child recreacted")
  return (
    <div>
        <h2>Child comp created</h2>
    </div>
  )
})

export default CounterChild