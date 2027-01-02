import React from 'react';
import AddProduct from './AddProduct';
import ViewProduct from './ViewProduct';
import {
    BrowserRouter,
    Routes,
    Route,
    Link
} from 'react-router-dom';
import ProductEdit from './ProductEdit';



function App() {

    return (

        <>

          <nav className="bg-gray-900 text-white shadow-lg">

    <div className="container mx-auto px-6 py-4 flex items-center justify-between">

        <Link
            className="text-2xl font-bold text-white hover:text-blue-400"
            to="/"
        >
            Product App
        </Link>

        <div className="flex items-center gap-6">

            <Link
                className="text-gray-300 hover:text-white transition duration-300"
                to="/"
            >
                Add Product
            </Link>

            <Link
                className="text-gray-300 hover:text-white transition duration-300"
                to="/view"
            >
                View Products
            </Link>

        </div>

    </div>

</nav>

            <Routes>

                <Route path="/" element={<AddProduct />} />

                <Route path="/view" element={<ViewProduct />} />
                 <Route path="/edit/:id" element={<ProductEdit />} />

            </Routes>

        </>

    );

}

export default App;