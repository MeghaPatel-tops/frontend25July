import { gql } from "@apollo/client";

export const GET_PRODUCTS = gql`
query  {
 products{
  id
   productname
   price
   qty
 }
}

`

export const ADD_PRODUCT=gql`
  mutation  AddProduct($productname: String !,$price: Float !,$qty: Int !){
      addProduct(productname:$productname,price:$price,qty:$qty){
        id
        productname
        price
        qty
      }
  }
` 