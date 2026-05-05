import { placeOrder,placeScripBook,GetOfflineClientData } from "@services/transactions/transactions.service";
import axios from "axios";
import { appendFileSync } from "fs";

const fetch = require("node-fetch");

const base_url =
  "https://tmjzkcmbhq42epijtw7yvbowmi0auqug.lambda-url.ap-south-1.on.aws";

//to login user
const login_api = async (args) => {
  const options = {
    method: "GET",
    headers: {
      email: args.email,
      password: args.password,
    },
    // body: JSON.stringify({
    //   email: args.email,
    //   password: args.password,
    // }),
  };

  try {
    const response = await fetch(`${base_url}/api/dev/auth`, options);

    const json = await response.json();
    // 
    const token = json.token;
    
    const data = json.data;
    const resData = {};
    resData["status"] = json.status;
    resData["token"] = json.token;
    resData["is_verified"] = data[0].is_verified;
    resData["firstname"] = data[0].first_name;
    resData["lastname"] = data[0].last_name;
    resData["address"] = data[0].address;
    resData["email"] = data[0].email;
    resData["phone"] = data[0].phone;
    resData["profile_pic"] = data[0].profile_pic;

    
    // return token;
    //whole credentials of login user details
    return resData;
  } catch (error) {
    
    
    return error;
  }
};

const SignUp_api = async (args) => {
  const options = {
    method: "POST",
    headers: {
      firstname: args.first_name,
      lastname: args.last_name,
      email: args.email,
      password: args.password,
    },
    body: JSON.stringify({
      firstname: args.first_name,
      lastname: args.last_name,
      email: args.email,
      password: args.password,
    }),
  };
  try {
    const response = await fetch(`${base_url}/api/dev/auth`, options);
    if (!response.ok) {
      throw new Error("Post Response might be corrupted");
    }
    const userdata = await response.json();
    // 
    const resdata = {};
    resdata["status"] = userdata.status;
    resdata["message"] = userdata.message;
    resdata["date_joined"] = userdata.data[0].date_joined;
    resdata["email"] = userdata.data[0].email;
    resdata["password"] = userdata.data[0].password;
    resdata["firstname"] = userdata.data[0].first_name;
    resdata["lastname"] = userdata.data[0].last_name;
    resdata["is_verified"] = userdata.data[0].is_verified;

    
    return resdata;
  } catch (error) {
    
    
    return error;
  }
};

//to place order
const placeOrder_api = async (data, apiToken) => {
  try {
    var response = await placeOrder(data);
    return response;
  } catch (error) {
    return error;
  }
};


export const GetOfflineClient1 = async (id) => {
  try {
    var response = await GetOfflineClientData(id);
    return response;
  } catch (error) {
    return error;
  }
};



const handlerPlaceScripBook = async (data, apiToken) => {
  try {
    var response = await placeScripBook(data);
    return response;
  } catch (error) {
    return error;
  }
};

//get stock symbols list
const getStockSymbolsList = async () => {
  try {
    var symbolList = await axios.get(
      "http://content.indiainfoline.com/IIFLTT/Scripmaster.csv"
    );
    symbolList = symbolList.data;

    
    // 
    appendFileSync("./src/renderer/public/symbolsList.csv", symbolList);
  } catch (error) {
    
    
    return "error";
  }
};

export { login_api, placeOrder_api, SignUp_api, getStockSymbolsList,handlerPlaceScripBook };
