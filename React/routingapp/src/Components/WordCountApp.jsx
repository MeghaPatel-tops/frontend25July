import React, { useState } from 'react'

function WordCountApp() {
    const [address, setAddress] = useState("")
    const [count, setCount] = useState(0)
    const handleChange = (e) => {
        const val = e.target.value.trimStart()
        //val = val.trimStart()
        let SearchChar = " ";
        let pos= 0;
        let c=0
        while (pos < val.length) {
            if (val[pos] === " ") {
                c++;
            }
            pos++;
        }
        setCount(c)

    }
    return (
        <div>
            <textarea name="strcount" id="" className='border' onChange={handleChange}></textarea>
            <p>{`You added ${count} word`}</p>
        </div>
    )
}

export default WordCountApp