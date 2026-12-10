
const { gql } = require('apollo-server-express');
const express = require('express')

const cors = require("cors");

const { ApolloServer } = require("@apollo/server");
const { expressMiddleware } = require("@as-integrations/express5");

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
        products:()=>{
            return products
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