
const { gql } = require('apollo-server-express');
const express = require('express')

const cors = require("cors");

const { ApolloServer } = require("@apollo/server");
const { expressMiddleware } = require("@as-integrations/express5");
const { default: axios } = require('axios');

const TypeDefs = gql`
    type Product{
        id:ID!
        productname:String!
        price:Float!
        qty:Int!
    }
    type Query{
        products:[Product]
    }
    type Mutation{
        addProduct(productname: String!,price: Float!,qty: Int!):Product
        delProduct(id:ID!):Boolean
        updateProduct(productname: String!,price: Float!,qty: Int!,id:ID !):Product
    }  

`

let products = [
    {
        id: "1",
        productname: "HP Laptop",
        price: 55000,
        qty: 10
    },
    {
        id: "2",
        productname: "Dell Laptop",
        price: 65000,
        qty: 5
    }
];

const resolvers ={
    Query:{
        products:async()=>{
            try {
                let res = await axios.get('http://localhost:3000/products');
                return res.data;
            } catch (error) {
               return error
            }
        }
    },
    Mutation:{
        addProduct:async(_,args)=>{
            try {
                let productData = args;
                let res = await axios.post('http://localhost:3000/products',productData);
                console.log(res.data);
                
                return res.data;
            } catch (error) {
                console.log(err)
            }
        }
        ,
        delProduct:async(_,{id})=>{
            try {
                console.log(id)
                let res = await axios.delete('http://localhost:3000/products/'+id);
                 return result ? true : false;
            } catch (error) {
                return false
            }
        }
        ,updateProduct:async(_,args)=>{
            try {
                let productData = args;
                let res = await axios.put(`http://localhost:3000/products/${productData.id}`,productData);
                console.log(res.data);
                
                return res.data;
            } catch (error) {
                console.log(err)
            }
        }
    }
}



async function serverStart(){

    const app = express();
    const server = new ApolloServer({
    typeDefs:TypeDefs,
    resolvers:resolvers
    })
    await server.start();

    app.use(
        "/graphql",
        cors(),
        express.json(),
        expressMiddleware(server)
    );
     app.listen(5000, () => {
        console.log("Server running at http://localhost:5000/graphql");
    });
}
serverStart()