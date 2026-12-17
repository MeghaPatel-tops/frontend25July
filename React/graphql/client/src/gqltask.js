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

export const UPDATE_PRODUCT=gql`
  mutation  updateProduct($productname: String !,$price: Float !,$qty: Int !,$id:ID!){
      updateProduct(productname:$productname,price:$price,qty:$qty,id:$id){
        id
        productname
        price
        qty
      }
  }
` 

export const DEL_PRODUCT=gql`
  mutation delProduct($id :ID!)
     {
      delProduct(id:$id)
     }
`